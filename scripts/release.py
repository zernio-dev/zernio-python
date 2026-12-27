"""Release decisions for CI (Python 3.11+). No registry writes here."""

import ast
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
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


def plan(version, tag, released_at, now):
    # After an interrupted upload, retry the same commit, even if develop
    # already contains new work. Never allocate another patch over a partial pair.
    commit = git(
        "log", "-1", "--format=%H", "-G", "^version = ", "--", "pyproject.toml"
    )
    if (
        git("show", "-s", "--format=%s", commit) == f"chore: prepare SDK v{version}"
        and tag != f"v{version}"
    ):
        return "resume", commit
    if (now - released_at).total_seconds() < 3600:
        return "defer", ""
    return "generate", ""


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
        raise ValueError(
            f"{project} needs {needed} bytes, only {limit - used} available. Check PyPI quota and the repository limit variable."
        )
    print(f"{project} {version}: {used} bytes stored, {needed} to upload")


def check_pair(version, verify):
    for project in ("late-sdk", "zernio-sdk"):
        base = project.replace("-", "_") + "-" + version
        files = [Path("dist", base + ext) for ext in (".tar.gz", "-py3-none-any.whl")]
        limit = int(os.environ.get(project.split("-")[0].upper() + "_LIMIT_GIB") or 10)
        with urllib.request.urlopen(
            f"https://pypi.org/pypi/{project}/json", timeout=30
        ) as response:
            check_files(
                project,
                json.load(response)["releases"],
                version,
                files,
                limit * 2**30,
                verify,
            )


def output(**values):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as stream:
        for key, value in values.items():
            print(f"{key}={value}", file=stream)


def main(command):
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
        )
        print(f"Latest release {tag}, mode: {mode}")
        output(mode=mode, commit=commit, tag=tag, version=version)
    elif command == "changes":
        output(changed=str(changed(os.environ["LAST_TAG"])).lower())
    elif command in ("preflight", "verify"):
        check_pair(version, command == "verify")
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(sys.argv[1])
