"""Guard the release zip verifier against silent drift.

A release zip must match its tag entry for entry, byte for byte. These tests
use a small temporary repository so they run without network access or tags
from this repository.
"""

import importlib.util
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

spec = importlib.util.spec_from_file_location(
    "verify_release_zip", ROOT / "maintainers/verify_release_zip.py"
)
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


def git(repo, *args):
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


class TheReleaseZipVerifier(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        (self.repo / "docs").mkdir()
        (self.repo / "docs" / "page.md").write_bytes(b"# Page\nline\n")
        (self.repo / "README.md").write_bytes(b"# Top\n")
        git(self.repo, "add", "README.md", "docs/page.md")
        git(
            self.repo,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-q",
            "-m",
            "fixture",
        )
        git(self.repo, "tag", "vTEST")
        self.zip_path = Path(self.tmp.name) / "release.zip"

    def make_zip(self, entries):
        with zipfile.ZipFile(self.zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, data in sorted(entries.items()):
                if data is None:
                    archive.writestr(name, b"")
                else:
                    archive.writestr(name, data)

    def expected(self):
        return {
            "README.md": b"# Top\n",
            "docs/": None,
            "docs/page.md": b"# Page\nline\n",
        }

    def test_matching_zip_passes(self):
        self.make_zip(self.expected())
        errors, files, dirs = verifier.verify(self.repo, "vTEST", self.zip_path)
        self.assertEqual(errors, [])
        self.assertEqual((files, dirs), (2, 1))

    def test_changed_content_fails(self):
        entries = self.expected()
        entries["docs/page.md"] = b"# Page\nchanged\n"
        self.make_zip(entries)
        errors, _files, _dirs = verifier.verify(self.repo, "vTEST", self.zip_path)
        self.assertIn("content differs: docs/page.md", errors)

    def test_line_ending_change_fails(self):
        entries = self.expected()
        entries["docs/page.md"] = b"# Page\r\nline\r\n"
        self.make_zip(entries)
        errors, _files, _dirs = verifier.verify(self.repo, "vTEST", self.zip_path)
        self.assertIn("content differs: docs/page.md", errors)

    def test_missing_and_extra_entries_fail(self):
        entries = self.expected()
        del entries["README.md"]
        entries["extra.txt"] = b"extra\n"
        self.make_zip(entries)
        errors, _files, _dirs = verifier.verify(self.repo, "vTEST", self.zip_path)
        self.assertIn("missing from zip: README.md", errors)
        self.assertIn("unexpected in zip: extra.txt", errors)

    def test_zip_is_checked_against_the_tag_not_the_working_tree(self):
        self.make_zip(self.expected())
        (self.repo / "README.md").write_bytes(b"# Changed after tag\n")
        errors, _files, _dirs = verifier.verify(self.repo, "vTEST", self.zip_path)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
