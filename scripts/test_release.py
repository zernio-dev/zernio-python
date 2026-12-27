"""Offline regression checks for the develop release workflow (Python 3.11+)."""

import hashlib
import io
import json
import os
import subprocess
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

import release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        # Expected warning paths in these fixtures must not raise CI annotations.
        self.log = io.StringIO()
        capture = patch("sys.stdout", self.log)
        capture.start()
        self.addCleanup(capture.stop)

    def test_non_develop_events_stop_before_any_side_effect(self):
        for ref in ("refs/heads/main", "refs/heads/topic", "refs/tags/develop"):
            for event in (
                "push",
                "workflow_dispatch",
                "repository_dispatch",
                "schedule",
            ):
                with (
                    self.subTest(ref=ref, event=event),
                    patch.dict(os.environ, GITHUB_REF=ref, GITHUB_EVENT_NAME=event),
                    patch.object(release.subprocess, "run") as run,
                    patch.object(release.subprocess, "check_output") as lookup,
                    patch.object(release, "registry") as registry,
                    patch.object(release, "output") as output,
                ):
                    for command in (
                        "plan",
                        "next",
                        "changes",
                        "preflight",
                        "warn",
                        "publish",
                        "release",
                    ):
                        release.main(command)
                    run.assert_not_called()
                    lookup.assert_not_called()
                    registry.assert_not_called()
                    output.assert_not_called()
                    self.assertIn("Only develop can release", self.log.getvalue())

    def planned_release(self, branch, event, *, local, tag, age, zernio, late):
        now = datetime.now(timezone.utc)
        last = json.dumps({"tagName": tag, "publishedAt": (now - age).isoformat()})

        def git(command, *_args):
            return {
                "log": "sha",
                "show": "ordinary commit",
                "tag": tag,
                "rev-parse": "sha",
            }[command]

        def registry(project):
            latest = zernio if project == "zernio-sdk" else late
            return {"info": {"version": latest}, "releases": {}}

        with (
            patch.dict(
                os.environ,
                GITHUB_REF=f"refs/heads/{branch}",
                GITHUB_EVENT_NAME=event,
                RELEASE_INTERVAL_HOURS="24",
            ),
            patch.object(
                Path, "read_text", return_value=f'[project]\nversion="{local}"'
            ),
            patch.object(release, "git", side_effect=git),
            patch.object(release.subprocess, "check_output", return_value=last),
            patch.object(release, "registry", side_effect=registry),
            patch.object(release, "output") as output,
        ):
            release.main("plan")
            return output.call_args.kwargs if output.called else None

    def test_main_first_develop_skips_occupied_pin(self):
        # A legacy main release already took 481 while develop still says 480.
        state = {
            "local": "1.6.480",
            "tag": "v1.6.481",
            "age": timedelta(days=2),
            "zernio": "1.6.481",
            "late": "1.6.478",
        }
        self.assertIsNone(self.planned_release("main", "push", **state))
        for event in ("schedule", "repository_dispatch", "push", "workflow_dispatch"):
            plan = self.planned_release("develop", event, **state)
            self.assertEqual((plan["mode"], plan["version"]), ("generate", "1.6.482"))

    def test_develop_first_main_cannot_reserve_the_next_patch(self):
        state = {
            "local": "1.6.481",
            "tag": "v1.6.481",
            "age": timedelta(hours=1),
            "zernio": "1.6.481",
            "late": "1.6.478",
        }
        self.assertEqual(
            self.planned_release("develop", "push", **state)["mode"], "defer"
        )
        for event in ("push", "workflow_dispatch"):
            self.assertIsNone(
                self.planned_release("main", event, **dict(state, local="1.6.482"))
            )
        manual = self.planned_release("develop", "workflow_dispatch", **state)
        self.assertEqual((manual["mode"], manual["version"]), ("generate", "1.6.482"))
        state["age"] = timedelta(hours=25)
        scheduled = self.planned_release("develop", "schedule", **state)
        self.assertEqual(
            (scheduled["mode"], scheduled["version"]), ("generate", "1.6.482")
        )

    def test_numeric_max_of_tags_registries_and_local(self):
        for local, tag, zernio, late, expected in (
            ("1.6.480", "v1.6.481", "1.6.482", "1.6.478", "1.6.483"),
            ("1.6.480", "v1.6.481", "1.6.480", "1.6.500", "1.6.501"),
            ("1.6.480", "v1.10.9", "1.9.99", "1.6.478", "1.10.10"),
            ("2.0.0", "v1.6.481", "1.6.481", "1.6.478", "2.0.1"),
        ):
            with (
                self.subTest(expected=expected),
                patch.object(release, "git", return_value=f"{tag}\nv1.6.99\nother"),
                patch.object(
                    release,
                    "registry",
                    side_effect=[
                        {"info": {"version": version}, "releases": {}}
                        for version in (zernio, late)
                    ],
                ),
            ):
                self.assertEqual(release.next_version(local), expected)

    def test_new_registry_pin_during_generation_advances_patch(self):
        with (
            patch.dict(os.environ, GITHUB_REF="refs/heads/develop", PROPOSED="1.6.481"),
            patch.object(
                Path, "read_text", return_value='[project]\nversion="1.6.480"'
            ),
            patch.object(release, "git", return_value="v1.6.480"),
            patch.object(
                release,
                "registry",
                return_value={
                    "info": {"version": "1.6.480"},
                    "releases": {"1.6.481": [{"size": 1}]},
                },
            ),
        ):
            release.main("next")
            self.assertEqual(self.log.getvalue().strip(), "1.6.482")

    def test_project_version_is_not_a_change(self):
        def project(version, name="late-sdk"):
            return release.metadata(f'[project]\nname="{name}"\nversion="{version}"')

        self.assertEqual(project("1"), project("2"))
        self.assertNotEqual(project("1"), project("1", "another"))

    def test_only_packaged_changes_trigger_release(self):
        old = '#   timestamp: old\nclass M:\n    a: int\n    "Field hint"'
        new = "#   timestamp: new\nclass M:\n    a: int"
        paths = "src/late/__init__.py\nsrc/late/models/_generated/models.py"
        project = '[project]\nversion="1"'

        with (
            patch.object(release, "git", side_effect=[paths, "", old, project]),
            patch.object(Path, "read_text", side_effect=[new, project]),
        ):
            self.assertFalse(release.changed("v1"))
        with (
            patch.object(release, "git", side_effect=[paths, "", old]),
            patch.object(Path, "read_text", return_value=new.replace("int", "str")),
        ):
            self.assertTrue(release.changed("v1"))
        with patch.object(
            release, "git", return_value="src/late/mcp/generated_tools.py"
        ):
            self.assertTrue(release.changed("v1"))

    def test_automatic_spacing_and_manual_override(self):
        now = datetime.now(timezone.utc)
        with patch.object(release, "git", return_value="previous release"):

            def mode(seconds, **kwargs):
                return release.plan(
                    "1.2.3", "v1.2.3", now - timedelta(seconds=seconds), now, **kwargs
                )[0]

            self.assertEqual(mode(86399), "defer")
            self.assertEqual(mode(86400), "generate")
            self.assertEqual(mode(3600, interval_hours=""), "defer")
            self.assertEqual(mode(3600, interval_hours="1"), "generate")
            self.assertEqual(mode(86400, interval_hours="48"), "defer")
            self.assertEqual(mode(1, manual=True), "generate")
            with self.assertRaises(ValueError):
                mode(1, interval_hours="0")

    def test_zernio_only_commit_resumes_until_tagged_then_rechecks_both_next_version(
        self,
    ):
        now = datetime.now(timezone.utc)
        subject = "chore: prepare SDK v1.6.481"
        with patch.object(release, "git", side_effect=["sha", subject, ""]):
            self.assertEqual(
                release.plan("1.6.481", "v1.6.480", now, now), ("resume", "sha")
            )
        with patch.object(release, "git", side_effect=[subject, "zernio-sdk"]):
            self.assertEqual(release.intended_projects("1.6.481"), ["zernio-sdk"])
        with patch.object(release, "git", side_effect=["sha", subject]):
            self.assertEqual(
                release.plan("1.6.481", "v1.6.481", now, now), ("defer", "")
            )
        with patch.object(release, "git", side_effect=["sha", subject, "v1.6.481"]):
            self.assertEqual(
                release.plan("1.6.481", "v1.6.482", now, now), ("defer", "")
            )
        with patch.object(release, "git", return_value=subject):
            self.assertEqual(release.intended_projects("1.6.482"), release.PROJECTS)

    def test_2026_12_27_full_late_publishes_and_tags_only_zernio(self):
        # Actual PyPI totals and compact wheel/sdist sizes on 2026-12-27.
        used = {"zernio-sdk": 10_710_179_558, "late-sdk": 10_733_945_771}
        sizes = {
            "zernio-sdk": (2_046_773, 2_167_181),
            "late-sdk": (2_046_733, 2_167_164),
        }
        version = "1.6.481"
        with TemporaryDirectory() as root:
            files = {}
            for project, lengths in sizes.items():
                files[project] = [
                    Path(root) / f.name for f in release.artifacts(project, version)
                ]
                for path, size in zip(files[project], lengths, strict=True):
                    with path.open("wb") as stream:
                        stream.truncate(size)

            def registry(url, **_kwargs):
                project = url.split("/")[-2]
                data = {"releases": {"older": [{"size": used[project]}]}}
                return io.BytesIO(json.dumps(data).encode())

            with (
                patch.dict(os.environ, {"ZERNIO_LIMIT_GIB": "", "LATE_LIMIT_GIB": ""}),
                patch.object(release.urllib.request, "urlopen", side_effect=registry),
                patch.object(release, "artifacts", side_effect=lambda p, _v: files[p]),
            ):
                ready, full = release.preflight(version, release.PROJECTS)
                self.assertEqual((ready, full), (["zernio-sdk"], ["late-sdk"]))
                self.assertIn(
                    "::warning::late-sdk needs 4213897 bytes, only 3472469 available",
                    self.log.getvalue(),
                )
                with (
                    patch.object(release, "publish_project") as upload,
                    patch.object(release, "quota_issue"),
                    patch.object(release, "git", return_value="sha"),
                    patch.object(release.subprocess, "run") as run,
                ):
                    published = release.publish(version, ready)
                    release.create_release(version, published)
                    upload.assert_called_once_with("zernio-sdk", version)
                    args = " ".join(map(str, run.call_args.args[0]))
                    self.assertIn("v1.6.481", args)
                    self.assertIn("zernio-sdk==1.6.481", args)
                    self.assertNotIn("late-sdk", args)
                    self.assertNotIn("late_sdk", args)
                os.environ["LATE_LIMIT_GIB"] = "20"
                self.assertEqual(
                    release.preflight("1.6.482", release.PROJECTS),
                    (list(release.PROJECTS), []),
                )
                used["zernio-sdk"] = 10 * 2**30 - 1
                self.assertEqual(
                    release.preflight("1.6.482", release.PROJECTS),
                    (["late-sdk"], ["zernio-sdk"]),
                )
                os.environ["LATE_LIMIT_GIB"] = "10"
                self.assertEqual(
                    release.preflight("1.6.482", release.PROJECTS),
                    ([], list(release.PROJECTS)),
                )

    def test_quota_rejection_during_upload_is_not_a_failed_zernio_release(self):
        with (
            patch.object(release, "quota_issue") as issue,
            patch.object(release, "check_project") as verify,
            patch.object(
                release.subprocess,
                "run",
                side_effect=[
                    subprocess.CompletedProcess([], 0, "", ""),
                    subprocess.CompletedProcess(
                        [], 1, "", "400 Project size too large."
                    ),
                ],
            ),
        ):
            self.assertEqual(release.publish("1", release.PROJECTS), ["zernio-sdk"])
            verify.assert_called_once_with("zernio-sdk", "1", verify=True)
            self.assertEqual(
                issue.call_args_list,
                [call("zernio-sdk", full=False), call("late-sdk", full=True)],
            )

    def test_other_upload_errors_still_retry_and_fail(self):
        with (
            patch.object(release.time, "sleep"),
            patch.object(
                release.subprocess,
                "run",
                return_value=subprocess.CompletedProcess([], 1, "", "upload timeout"),
            ) as upload,
            self.assertRaises(RuntimeError),
        ):
            release.publish_project("late-sdk", "1")
        self.assertEqual(upload.call_count, 3)

    def test_one_quota_issue_until_recovery(self):
        existing = json.dumps(
            [
                {
                    "number": 123,
                    "title": "PyPI project storage full: late-sdk",
                    "author": {"login": "app/github-actions"},
                }
            ]
        )
        with (
            patch.object(
                release.subprocess,
                "check_output",
                side_effect=["[]", existing, existing],
            ),
            patch.object(release.subprocess, "run") as run,
        ):
            release.quota_issue("late-sdk", full=True)
            release.quota_issue("late-sdk", full=True)
            release.quota_issue("late-sdk", full=False)
        self.assertEqual(
            [c.args[0][2] for c in run.call_args_list], ["create", "close"]
        )

    def test_quota_partial_retry_and_digest(self):
        with TemporaryDirectory() as root:
            a, b = Path(root) / "a", Path(root) / "b"
            a.write_bytes(b"wheel")
            b.write_bytes(b"source")
            item = {
                "size": 5,
                "filename": "a",
                "digests": {"sha256": hashlib.sha256(b"wheel").hexdigest()},
            }
            args = ("sdk", {"v": [item]}, "v", [a, b])
            with self.assertRaisesRegex(ValueError, "only 5"):
                release.check_files(*args, 10)
            release.check_files(*args, 11)
            with self.assertRaisesRegex(ValueError, "Missing"):
                release.check_files(*args, 11, verify=True)
            a.write_bytes(b"other")
            with self.assertRaisesRegex(ValueError, "different"):
                release.check_files(*args, 11)


if __name__ == "__main__":
    unittest.main()
