"""Coordinate independent PyPI uploads from develop."""

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import tomllib
from build_dist import compact_models


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def metadata(text):
    project = tomllib.loads(text)["project"]
    project.pop("version")
    return project


def changed(tag):
    # Compare to the last release, including hand-written changes and new files.
    # This intentionally counts MCP descriptions: they are visible to agents.
    models = "src/late/models/_generated/models.py"
    init = "src/late/__init__.py"
    paths = set(git("diff", "--cached", "--name-only", tag, "--", "src").splitlines())
    if paths - {models, init}:
        return True
    if init in paths and git("diff", "--cached", '-I^__version__ = "', tag, "--", init):
        return True
    if models in paths:
        # Field comments and the generator timestamp are not shipped code.
        before = compact_models(git("show", f"{tag}:{models}"))
        after = compact_models(Path(models).read_text())
        if ast.dump(ast.parse(before)) != ast.dump(ast.parse(after)):
            return True
    return metadata(git("show", f"{tag}:pyproject.toml")) != metadata(
        Path("pyproject.toml").read_text()
    )


def plan(version, tag, released_at, now, *, manual=False, interval_hours=24):
    # After an interrupted upload, retry the same commit, even if develop
    # already contains new work. A completed tag covers exactly the projects
    # published for that version, even when only one project had room.
    commit = git(
        "log", "-1", "--format=%H", "-G", "^version = ", "--", "pyproject.toml"
    )
    if (
        git("show", "-s", "--format=%s", commit) == f"chore: prepare SDK v{version}"
        and tag != f"v{version}"
        and not git("tag", "--list", f"v{version}")
    ):
        return "resume", commit
    if manual:
        return "generate", ""
    hours = int(interval_hours or 24)
    if hours <= 0:
        raise ValueError("RELEASE_INTERVAL_HOURS must be a positive integer")
    if now - released_at < timedelta(hours=hours):
        return "defer", ""
    return "generate", ""


PROJECTS = ("zernio-sdk", "late-sdk")
RELEASE_REF = "refs/heads/develop"


def registry(project):
    with urllib.request.urlopen(
        f"https://pypi.org/pypi/{project}/json", timeout=30
    ) as response:
        return json.load(response)


def version_parts(version):
    if not re.fullmatch(r"v?[0-9]+[.][0-9]+[.][0-9]+", version):
        raise ValueError(f"Expected a stable SDK version, got {version!r}")
    return tuple(map(int, version.removeprefix("v").split(".")))


def next_version(local):
    # The latest GitHub release by date need not be the highest numeric tag.
    versions = [version_parts(local)]
    for tag in git("tag", "--list").splitlines():
        if re.fullmatch(r"v?[0-9]+[.][0-9]+[.][0-9]+", tag):
            versions.append(version_parts(tag))
    for project in PROJECTS:
        data = registry(project)
        versions.append(version_parts(data["info"]["version"]))
        # Also avoid occupied pins above the advertised latest (e.g. yanks).
        for name, files in data["releases"].items():
            if files and re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", name):
                versions.append(version_parts(name))
    major, minor, patch = max(versions)
    return f"{major}.{minor}.{patch + 1}"


class QuotaFull(ValueError):
    """Only a confirmed project storage limit permits skipping an upload."""


def check_files(project, releases, version, files, limit, verify=False):
    used = sum(item["size"] for release in releases.values() for item in release)
    existing = {
        item["filename"]: item["digests"]["sha256"]
        for item in releases.get(version, [])
    }
    needed = 0
    for path in files:
        if path.name in existing:
            if hashlib.sha256(path.read_bytes()).hexdigest() != existing[path.name]:
                raise ValueError(f"{path.name} already exists with different bytes")
        elif verify:
            raise ValueError(f"Missing on PyPI: {path.name}")
        else:
            needed += path.stat().st_size
    if needed and used + needed > limit:
        raise QuotaFull(
            f"{project} needs {needed} bytes, only {max(limit - used, 0)} available. Check PyPI quota and the repository limit variable."
        )
    print(f"{project} {version}: {used} bytes stored, {needed} to upload")


def artifacts(project, version):
    base = project.replace("-", "_") + "-" + version
    return [Path("dist", base + ext) for ext in (".tar.gz", "-py3-none-any.whl")]


def check_project(project, version, *, verify=False):
    limit = int(os.environ.get(project.split("-")[0].upper() + "_LIMIT_GIB") or 10)
    check_files(
        project,
        registry(project)["releases"],
        version,
        artifacts(project, version),
        limit * 2**30,
        verify,
    )


def intended_projects(version):
    # The generated commit records the original preflight decision. A quota
    # increase during an interrupted run must not add an older, skipped pin.
    if git("show", "-s", "--format=%s", "HEAD") == f"chore: prepare SDK v{version}":
        saved = git(
            "show", "-s", "--format=%(trailers:key=PyPI-Projects,valueonly)", "HEAD"
        )
        if saved:
            return project_list(saved)
    return PROJECTS


def project_list(names):
    projects = names.split()
    if not projects or not set(projects) <= set(PROJECTS):
        raise ValueError("Expected known SDK project names")
    return projects


def preflight(version, projects):
    ready, full = [], []
    for project in projects:
        try:
            check_project(project, version)
        except QuotaFull as exc:
            print(f"::warning::{exc} Skipping {project} {version}.")
            full.append(project)
        else:
            ready.append(project)
    return ready, full


def quota_issue(project, *, full):
    # The shared workflow concurrency group serializes this lookup and create.
    title = f"PyPI project storage full: {project}"
    try:
        issues = json.loads(
            subprocess.check_output(
                [
                    "gh",
                    "issue",
                    "list",
                    "--state",
                    "open",
                    "--search",
                    f'in:title "{title}"',
                    "--json",
                    "number,title,author",
                ]
            )
        )
        match = next(
            (
                i
                for i in issues
                if i["title"] == title
                and (i.get("author") or {}).get("login")
                in ("app/github-actions", "github-actions[bot]", "github-actions")
            ),
            None,
        )
        if full and not match:
            variable = project.split("-")[0].upper() + "_LIMIT_GIB"
            subprocess.run(
                [
                    "gh",
                    "issue",
                    "create",
                    "--title",
                    title,
                    "--body",
                    f"PyPI lacks space for {project}. Check its quota and set {variable} to the approved total. "
                    "The next new version with room will publish automatically. Skipped versions will not be backfilled.",
                ],
                check=True,
            )
        elif not full and match:
            subprocess.run(["gh", "issue", "close", str(match["number"])], check=True)
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as exc:
        # A GitHub issue outage must not suppress an otherwise valid upload.
        print(f"::warning::Could not update the quota issue for {project}: {exc}")


def publish_project(project, version):
    for attempt in range(1, 4):
        result = subprocess.run(
            [
                "uv",
                "publish",
                "--check-url",
                "https://pypi.org/simple",
                *artifacts(project, version),
            ],
            capture_output=True,
            text=True,
        )
        # PyPI can still reject the upload if the configured limit is stale.
        if (
            result.returncode
            and "project size too large" in (result.stdout + result.stderr).lower()
        ):
            raise QuotaFull(f"PyPI rejected {project} {version} for project storage")
        if not result.returncode:
            try:
                check_project(project, version, verify=True)
                return
            except (OSError, ValueError, KeyError) as exc:
                print(f"::warning::Could not verify {project} {version}: {exc}")
        print(f"::warning::Could not confirm {project} {version} on attempt {attempt}")
        if attempt < 3:
            time.sleep(30 * attempt)
    raise RuntimeError(
        f"Upload or verification failed for {project} {version} after three attempts"
    )


def publish(version, projects):
    published = []
    for project in projects:
        try:
            publish_project(project, version)
        except QuotaFull as exc:
            print(f"::warning::{exc}. Skipping this project.")
            quota_issue(project, full=True)
        else:
            published.append(project)
            quota_issue(project, full=False)
    return published


def create_release(version, projects):
    files = [path for project in projects for path in artifacts(project, version)]
    pins = " or ".join(f"{project}=={version}" for project in projects)
    subprocess.run(
        [
            "gh",
            "release",
            "create",
            f"v{version}",
            *files,
            "--target",
            git("rev-parse", "HEAD"),
            "--title",
            f"v{version}",
            "--generate-notes",
            "--notes",
            f"Install {pins}.",
        ],
        check=True,
    )


def output(**values):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
        for key, value in values.items():
            print(f"{key}={value}", file=stream)


def main(command):
    # Guard the CLI too, including the upload, tag and issue commands.
    if os.environ.get("GITHUB_REF") != RELEASE_REF:
        print("::notice::Skipping Python SDK publication. Only develop can release.")
        return
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    if command == "plan":
        release = json.loads(
            subprocess.check_output(
                ["gh", "release", "view", "--json", "tagName,publishedAt"]
            )
        )
        tag = release["tagName"]
        mode, commit = plan(
            version,
            tag,
            datetime.fromisoformat(release["publishedAt"]),
            datetime.now(timezone.utc),
            manual=os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch",
            interval_hours=os.environ.get("RELEASE_INTERVAL_HOURS"),
        )
        print(f"Latest release {tag}, mode: {mode}")
        # A retry is tied to the tested commit, including any files already on PyPI.
        proposed = next_version(version) if mode == "generate" else version
        line = version_parts(proposed)[:2]
        approval = (
            line != version_parts(tag)[:2]
            or version_parts(version)[:2] != version_parts(tag)[:2]
        )
        if approval and mode != "defer":
            print(
                f"::warning::Release line change ({tag}, local {version}, proposed {proposed}) requires approval."
            )
        output(
            mode=mode,
            commit=commit or git("rev-parse", "HEAD"),
            tag=tag,
            version=proposed,
            approval=str(approval and mode != "defer").lower(),
        )
    elif command == "next":
        # Re-read tags and registries after generation and tests, before building.
        candidate = next_version(version)
        if version_parts(candidate)[:2] != version_parts(os.environ["PROPOSED"])[:2]:
            raise ValueError(
                "The release line changed during generation. Run again for approval."
            )
        print(candidate)
    elif command == "changes":
        output(changed=str(changed(os.environ["LAST_TAG"])).lower())
    elif command == "preflight":
        ready, full = preflight(version, intended_projects(version))
        output(version=version, ready=" ".join(ready), full=" ".join(full))
    elif command == "warn":
        for project in project_list(os.environ["PROJECTS"]):
            quota_issue(project, full=True)
    elif command == "publish":
        published = publish(version, project_list(os.environ["PROJECTS"]))
        output(published=" ".join(published))
    elif command == "release":
        create_release(version, project_list(os.environ["PROJECTS"]))
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(sys.argv[1])
