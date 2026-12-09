"""Tests for the S2 planning code (scripts/s2/s2_lib.py): index split, source_path rewrite, link breaks, moves."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE.parent / "scripts" / "s2"))
import s2_lib as lib  # noqa: E402

INDEX = """# Architecture Decision Records - index
Intro line.
## Index
| ADR | Title | Decision | Status | Feature | Drivers |
|---|---|---|---|---|---|
| [ADR-000](ADR-000-a.md) | Record decisions | One MADR per decision. | accepted | all | Process |
| [ADR-001](ADR-001-b.md) | One lock | Lock it. | accepted | 2 | FR-14 |
| [ADR-006](ADR-006-c.md) | Python tools | Python. | accepted | all | Process |
## Features without ADRs
| Feature | Reason |
|---|---|
| 1 | Built before ADRs. Decisions in `pipeline/decisions/feature-1-decisions.md`. |
## Considered but not written as ADRs (Feature 2)
| Item | Why no ADR |
|---|---|
| x | y |
## Open questions for the human reviewer
| ID | ADR | Question | Status |
|---|---|---|---|
| Q-A | ADR-002 | Wording | Resolved |
| Q-C | ADR-011 | State files | Open |
## Developer gate
Plan `pipeline/plans/feature-2-plan.md` must be Approved.
## Traceability note
Note.
"""
PATHMAP = {"pipeline/decisions/feature-1-decisions.md": "sdlc-docs/state/workflows/feature-001/decisions.md",
           "pipeline/plans/feature-2-plan.md": "sdlc-docs/state/workflows/feature-002/plan.md"}


class SplitIndex(unittest.TestCase):
    def setUp(self):
        self.frame, self.product = lib.split_index(INDEX, PATHMAP, expect_product=1)

    def test_product_rows_and_sections_move(self):
        self.assertIn("| [ADR-001](ADR-001-b.md)", self.product)
        self.assertNotIn("ADR-000", self.product)
        self.assertIn("## Features without ADRs", self.product)
        self.assertIn("## Developer gate", self.product)
        self.assertIn("| Q-A |", self.product)
        self.assertNotIn("| Q-C |", self.product)

    def test_paths_in_the_product_index_are_rewritten(self):
        self.assertIn("sdlc-docs/state/workflows/feature-001/decisions.md", self.product)
        self.assertIn("sdlc-docs/state/workflows/feature-002/plan.md", self.product)
        self.assertNotIn("pipeline/plans/", self.product)

    def test_framework_index_keeps_its_rows_and_points_to_the_moved_ones(self):
        self.assertIn("| [ADR-000](ADR-000-a.md)", self.frame)
        self.assertIn("| [ADR-006](ADR-006-c.md)", self.frame)
        self.assertNotIn("| [ADR-001](", self.frame, "the extractor must not see a link row for a moved ADR")
        self.assertIn("| ADR-001 | One lock | Moved to the product index", self.frame)
        self.assertNotIn("## Features without ADRs", self.frame)
        self.assertNotIn("| Q-A |", self.frame)
        self.assertIn("| Q-C |", self.frame)
        self.assertIn("## Moved to the product index", self.frame)

    def test_rows_stay_in_number_order(self):
        order = [self.frame.index(x) for x in ("ADR-000", "ADR-001 |", "ADR-006")]
        self.assertEqual(order, sorted(order))

    def test_changed_index_aborts(self):
        with self.assertRaises(SystemExit):
            lib.split_index(INDEX.replace("## Developer gate", "## Gate"), PATHMAP, expect_product=1)
        with self.assertRaises(SystemExit):
            lib.split_index(INDEX.replace("| [ADR-001](ADR-001-b.md) | One lock | Lock it. | accepted | 2 | FR-14 |\n", ""), PATHMAP, expect_product=1)


class SourcePaths(unittest.TestCase):
    def test_rewrite_keeps_anchor_and_counts(self):
        t = '{"source_path": "pipeline/rules/a.md"}\n{"source_path": "pipeline/decisions/x.md#d-1"}\n{"source_path": "AGENTS.md"}'
        errs = []
        new, n = lib.source_path_rewrite(t, {"pipeline/rules/a.md": "k/a.md", "pipeline/decisions/x.md": "w/x/d.md"}, "f", errs)
        self.assertEqual(n, 2)
        self.assertIn('"k/a.md"', new)
        self.assertIn('"w/x/d.md#d-1"', new)
        self.assertIn('"AGENTS.md"', new)
        self.assertEqual(errs, [])

    def test_leftover_old_path_is_reported(self):
        errs = []
        lib.source_path_rewrite('{"source_path": "pipeline/bugs/zzz.md"}', {}, "f", errs)
        self.assertTrue(errs)


class MovesAndLinks(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.d, True)

    def put(self, rel, text="x"):
        p = self.d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_list_moves(self):
        for rel in ("pipeline/features/feature-3-demo.md", "pipeline/features/_template.md", "pipeline/plans/feature-3-plan.md",
                    "pipeline/bugs/bug-007-x.md", "pipeline/decisions/feature-3-decisions.md",
                    "pipeline/decisions/adr/ADR-004-e.md", "pipeline/decisions/adr/ADR-006-f.md",
                    "pipeline/rules/booking-conflicts.md", "pipeline/rules/security-baseline.md"):
            self.put(rel)
        got = dict(lib.list_moves(self.d))
        self.assertEqual(got["pipeline/features/feature-3-demo.md"], "sdlc-docs/state/workflows/feature-003/spec.md")
        self.assertEqual(got["pipeline/plans/feature-3-plan.md"], "sdlc-docs/state/workflows/feature-003/plan.md")
        self.assertEqual(got["pipeline/bugs/bug-007-x.md"], "sdlc-docs/state/workflows/bug-007/bug.md")
        self.assertEqual(got["pipeline/decisions/feature-3-decisions.md"], "sdlc-docs/state/workflows/feature-003/decisions.md")
        self.assertIn("pipeline/decisions/adr/ADR-004-e.md", got)
        self.assertNotIn("pipeline/decisions/adr/ADR-006-f.md", got)
        self.assertNotIn("pipeline/features/_template.md", got)
        self.assertNotIn("pipeline/rules/security-baseline.md", got)

    def test_link_breaks_are_found_and_unmoved_links_are_not(self):
        self.put("pipeline/bugs/bug-001-x.md", "see [spec](../features/feature-1-a.md) and [rule](../rules/r.md)")
        self.put("pipeline/features/feature-1-a.md", "back to [bug](../bugs/bug-001-x.md)")
        self.put("pipeline/rules/r.md", "rule")
        moves = [("pipeline/bugs/bug-001-x.md", "sdlc-docs/state/workflows/bug-001/bug.md"),
                 ("pipeline/features/feature-1-a.md", "sdlc-docs/state/workflows/feature-001/spec.md")]
        got = lib.link_breaks(self.d, moves, {})
        self.assertIn(("sdlc-docs/state/workflows/bug-001/bug.md", "../features/feature-1-a.md"), got)
        self.assertIn(("sdlc-docs/state/workflows/bug-001/bug.md", "../rules/r.md"), got)
        self.assertIn(("sdlc-docs/state/workflows/feature-001/spec.md", "../bugs/bug-001-x.md"), got)

    def test_link_that_still_resolves_is_not_a_break(self):
        self.put("a/one.md", "[two](two.md)")
        self.put("a/two.md", "x")
        moves = [("a/one.md", "b/one.md"), ("a/two.md", "b/two.md")]
        self.assertEqual(lib.link_breaks(self.d, moves, {}), [])


if __name__ == "__main__":
    unittest.main()
