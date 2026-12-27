"""Offline regression checks for the two publishing workflows (Python 3.11+)."""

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
