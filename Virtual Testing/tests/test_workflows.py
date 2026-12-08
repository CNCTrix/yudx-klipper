"""Guard the GitHub workflows against actions pinned to movable tags.

Every remote ``uses:`` line in every workflow must name a 40-hex commit SHA and
carry a ``# vX.Y.Z`` comment. A tag such as ``actions/checkout@v4`` can be moved
upstream, so the gate would silently start running different code with no change
in this repository. Local composite actions (``./...``) are exempt: they have no
tag to move and are already fixed to the commit that defines them.

Ported from the sibling ``corexy-klipper-config-gen`` repository, whose suite
enforces the same rule across its workflows.

Run from the repository root:

    python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PINNED = re.compile(
    "uses:[ ]+[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}[ ]+#[ ]+v[0-9]+([.][0-9]+)*$"
)


class WorkflowPinTests(unittest.TestCase):
    def test_every_action_is_pinned_to_a_sha_with_a_version(self):
        """No workflow may name an action by tag or branch."""
        directory = ROOT / ".github/workflows"
        workflows = sorted(
            set(directory.glob("*.yml")) | set(directory.glob("*.yaml"))
        )
        self.assertTrue(workflows, "no workflow files found")
        checked = 0
        for path in workflows:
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
                with self.subTest(workflow=path.name, line=number, text=line):
                    self.assertRegex(
                        line,
                        PINNED,
                        f"{path.name}:{number} must pin the action to a 40-hex "
                        f"commit SHA with a '# vX.Y.Z' comment",
                    )
        self.assertGreaterEqual(checked, 1, "expected the workflows to use actions")


if __name__ == "__main__":
    unittest.main()
