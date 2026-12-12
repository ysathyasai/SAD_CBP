import json
import unittest
from pathlib import Path

from scripts.render_order_lifecycle import MODEL_PATH, lifecycle_rows, markdown_cell, render

ROOT = Path(__file__).resolve().parent.parent


class OrderLifecycleExport(unittest.TestCase):
    def test_text_lifecycle_matches_current_staruml_model(self):
        model = json.loads((ROOT / MODEL_PATH).read_text(encoding="utf-8"))
        self.assertEqual((ROOT / "docs/order-lifecycle.md").read_text(encoding="utf-8"), render(model))
        rows = lifecycle_rows(model)
        edges = {(src, dst) for src, _, dst in rows}
        self.assertEqual(len(rows), len(edges))
        self.assertEqual(edges, {
            ("Initial", "PENDING"), ("PENDING", "CONFIRMED"),
            ("PENDING", "CANCELLED"), ("CONFIRMED", "CANCELLED"),
            ("CONFIRMED", "COMPLETED"), ("CANCELLED", "Final"),
            ("COMPLETED", "Final"),
        })

    def test_lifecycle_names_do_not_inject_markdown_cells_or_tags(self):
        self.assertEqual(markdown_cell("a|b\n<c>"), r"a\|b \<c\>")
