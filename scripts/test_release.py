"""Offline regression checks for the two publishing workflows (Python 3.11+)."""

import hashlib
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import release


class ReleaseTests(unittest.TestCase):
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

    def test_rolling_hour_and_pending_retry(self):
        now = datetime.now(timezone.utc)
        with patch.object(release, "git", return_value="previous release"):
            for seconds, expected in ((3599, "defer"), (3600, "generate")):
                mode, _ = release.plan(
                    "1.2.3", "v1.2.3", now - timedelta(seconds=seconds), now
                )
                self.assertEqual(mode, expected)
        with patch.object(
            release, "git", side_effect=["sha", "chore: prepare SDK v1.2.4"]
        ):
            self.assertEqual(
                release.plan("1.2.4", "v1.2.3", now, now), ("resume", "sha")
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
