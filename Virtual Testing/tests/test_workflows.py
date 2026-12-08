"""Guard the GitHub workflows and composite actions against movable tags.

Every remote ``uses:`` line must name a 40-hex commit SHA and carry a
``# vX.Y.Z`` comment. A tag such as ``actions/checkout@v4`` can be moved
upstream, so the gate would silently start running different code with no change
in this repository. Local composite actions (``./...``) are exempt: they have no
tag to move and are already fixed to the commit that defines them.

``.github/workflows`` is not the only place an action is named - a composite
action anywhere in the tree can pull in a remote one, so a tag there is the same
drift by another route.

The Klipper commit the gate builds is guarded the same way, and the weekly
drift watch has to keep existing: a gate that quietly goes back to cloning
master is the drift these tests exist to stop.

Ported from the sibling ``corexy-klipper-config-gen`` repository, whose suite
enforces the same rule across its workflows and composite actions.

Run from the repository root:

    python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"
"""

import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PINNED_ACTION = re.compile(
    "uses:[ ]+[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}[ ]+#[ ]+v[0-9]+([.][0-9]+)*$"
)

# Not part of the repository: dependencies, virtualenvs and caches can ship their
# own action.yml files that this project does not control.
IGNORED_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}


def find_action_files(root):
    """Every action.yml/action.yaml in the repository, outside dependencies."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in IGNORED_DIRS]
        found.extend(
            Path(dirpath) / name
            for name in filenames
            if name in ("action.yml", "action.yaml")
        )
    return sorted(found)


class WorkflowPinTests(unittest.TestCase):
    def _assert_actions_pinned(self, paths, kind):
        """Check every remote uses: line and return how many were checked."""
        checked = 0
        for path in paths:
            for number, raw in enumerate(
                path.read_text(encoding="utf-8").splitlines(), 1
            ):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("- "):
                    line = line[2:].strip()
                if not line.startswith("uses:"):
                    continue
                if line.startswith("uses: ./"):
                    continue
                checked += 1
                with self.subTest(kind=kind, file=path.name, line=number, text=line):
                    self.assertRegex(
                        line,
                        PINNED_ACTION,
                        f"{path.name}:{number} must pin the action to a 40-hex "
                        f"commit SHA with a '# vX.Y.Z' comment",
                    )
        return checked

    def test_every_action_is_pinned_to_a_sha_with_a_version(self):
        """No workflow may name an action by tag or branch."""
        directory = ROOT / ".github/workflows"
        workflows = sorted(
            set(directory.glob("*.yml")) | set(directory.glob("*.yaml"))
        )
        self.assertTrue(workflows, "no workflow files found")
        checked = self._assert_actions_pinned(workflows, "workflow")
        self.assertGreaterEqual(checked, 1, "expected the workflows to use actions")

    def test_composite_actions_pin_every_remote_use(self):
        """Composite action.yml files follow the same rule as workflows.

        Any directory can be used as ``uses: ./<path>``, so the whole tree is
        scanned rather than just ``.github/actions``. Dependency and cache
        directories are skipped: their contents are not this project's to pin.
        """
        self._assert_actions_pinned(find_action_files(ROOT), "composite action")

    def test_klipper_is_pinned_in_the_gate(self):
        """The gate builds a fixed Klipper commit, not the tip of master."""
        workflow = (ROOT / ".github/workflows/virtual-test.yml").read_text(
            encoding="utf-8"
        )
        pinned = re.search(
            r"KLIPPER_COMMIT:\s*\$\{\{\s*inputs\.klipper_ref\s*\|\|\s*"
            r"'([0-9a-f]{40})'\s*\}\}",
            workflow,
        )
        self.assertIsNotNone(
            pinned, "virtual-test.yml must default KLIPPER_COMMIT to a 40-hex commit"
        )
        self.assertNotIn(
            "git clone --depth=1 https://github.com/Klipper3d/klipper.git",
            workflow,
            "the gate must fetch the pinned commit, not clone the tip of master",
        )
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(
            pinned.group(1)[:7],
            readme,
            "README.md must name the Klipper commit the gate builds",
        )

    def test_klipper_drift_watch_runs_the_gate_against_master(self):
        """The weekly job must reuse the gate, not a second copy of it."""
        drift = (ROOT / ".github/workflows/klipper-drift.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("cron:", drift, "the drift watch must run on a schedule")
        self.assertIn(
            "uses: ./.github/workflows/virtual-test.yml",
            drift,
            "the drift watch must call the gate workflow",
        )
        self.assertIn("klipper_ref: master", drift)
        # A red scheduled run must not be silent: the failure has to open or
        # update an issue, which needs write access the repo default does not give.
        self.assertIn("if: failure()", drift)
        self.assertIn("issues: write", drift)
        self.assertIn("gh issue create", drift)
        self.assertIn("gh issue comment", drift)
        # A green run has to clear the issue again, or an open issue means nothing.
        self.assertIn("if: success()", drift)
        self.assertIn("gh issue close", drift)


if __name__ == "__main__":
    unittest.main()
