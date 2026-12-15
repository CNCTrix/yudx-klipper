"""Checks for the pinned read-only klipper-machine-catalog snapshot."""

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "machines" / "catalog-snapshot"


def snapshot(relative):
    return (SNAPSHOT / relative).read_text(encoding="utf-8")


def repo(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class CatalogSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.pin = json.loads(snapshot("PIN.json"))

    def test_the_pin_names_a_full_commit_and_gpl_licence(self):
        self.assertEqual(self.pin["source"],
                         "https://github.com/CNCTrix/klipper-machine-catalog")
        self.assertRegex(self.pin["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(self.pin["licence"], "GPL-3.0")
        licence = snapshot("LICENSE")
        self.assertIn("GNU GENERAL PUBLIC LICENSE", licence)
        self.assertIn("Version 3", licence)

    def test_every_pinned_file_matches_its_sha256(self):
        hashes = self.pin["sha256"]
        self.assertTrue(hashes, "PIN.json lists no file hashes")
        for relative, expected in sorted(hashes.items()):
            with self.subTest(relative=relative):
                path = SNAPSHOT / relative
                self.assertTrue(path.is_file(), "missing pinned file " + relative)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(digest, expected, relative)
        # Every copied record and the schema must be hashed, not left unpinned.
        for path in SNAPSHOT.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(SNAPSHOT).as_posix()
            if relative in ("PIN.json", "README.md"):
                continue
            self.assertIn(relative, hashes, "unpinned snapshot file " + relative)

    def test_only_corexy_records_are_pinned_and_all_are_unverified(self):
        files = sorted(p.name for p in (SNAPSHOT / "printers").glob("*.json"))
        expected = sorted(name + ".json" for name in self.pin["records"])
        self.assertEqual(files, expected)
        self.assertEqual(len(files), 11)
        self.assertEqual(self.pin["verified_count"], 0)
        seen = set()
        for name in files:
            record = json.loads(snapshot("printers/" + name))
            with self.subTest(record=name):
                self.assertEqual(record["id"] + ".json", name)
                self.assertNotIn(record["id"], seen, "duplicate record id")
                seen.add(record["id"])
                self.assertEqual(record["kinematics"], "corexy")
                self.assertIn(record["xy_motors"], (2, 4))
                for key in ("maker", "model", "build_volume_mm", "z_motors",
                            "klipper_status", "revisions", "provenance"):
                    self.assertIn(key, record)
                self.assertIsNone(record["provenance"]["verified_by"],
                                  "a verified record must not stay in the "
                                  "unverified snapshot")
        schema = json.loads(snapshot("schema/catalog.schema.json"))
        self.assertEqual(schema["title"], "Klipper machine record")

    def test_the_snapshot_never_feeds_profiles_or_config_generation(self):
        configure = repo("configure.py")
        printers_text = repo("machines/printers.json")
        self.assertNotIn("catalog-snapshot", configure)
        self.assertNotIn("catalog-snapshot", printers_text)
        families = json.loads(printers_text)["families"]
        keys = {profile["key"] for family in families
                for profile in family["profiles"]}
        for record_id in self.pin["records"]:
            self.assertNotIn(record_id, keys)
        converter = repo("Printer Config Converter/inspect_config.py")
        self.assertNotIn("catalog-snapshot", converter)

    def test_docs_credit_the_catalog_and_call_it_reference_only(self):
        references = repo("docs/references.md")
        printers = repo("docs/printers.md")
        self.assertIn("klipper-machine-catalog", references)
        self.assertIn("machines/catalog-snapshot", printers)
        flat = " ".join(printers.split())
        self.assertIn("unverified", flat.lower())
        self.assertIn("never used to generate", flat)


if __name__ == "__main__":
    unittest.main()
