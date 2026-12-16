import json
import shutil
import subprocess
import sys
import tempfile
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

    def test_write_command_preserves_existing_page_on_invalid_model(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            tool = fixture / "scripts" / "render_order_lifecycle.py"
            model = fixture / MODEL_PATH
            page = fixture / "docs" / "order-lifecycle.md"
            for path in (tool, model, page):
                path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "scripts" / tool.name, tool)
            page.write_text("Existing lifecycle page.\n", encoding="utf-8")
            model.write_text("{", encoding="utf-8")
            command = [sys.executable, "-B", str(tool), "--write"]
            bad = subprocess.run(command, cwd=fixture.parent, capture_output=True, check=False)
            self.assertEqual(bad.returncode, 1)
            self.assertEqual(page.read_text(encoding="utf-8"), "Existing lifecycle page.\n")
            shutil.copyfile(ROOT / MODEL_PATH, model)
            subprocess.run(command, cwd=fixture.parent, capture_output=True, check=True)
            self.assertEqual(page.read_text(encoding="utf-8"),
                             (ROOT / "docs/order-lifecycle.md").read_text(encoding="utf-8"))
            self.assertEqual(list(page.parent.iterdir()), [page])

    def test_duplicate_states_and_blank_labels_are_rejected(self):
        region = {
            "vertices": [{"_id": "a", "name": "Start"}, {"_id": "b", "name": "End"}],
            "transitions": [{
                "source": {"$ref": "a"}, "name": "Finish", "target": {"$ref": "b"}
            }],
        }
        root = {"_type": "UMLStateMachine", "name": "OrderLifecycleStateMachine",
                "regions": [region]}
        self.assertEqual(lifecycle_rows(root), [("Start", "Finish", "End")])
        region["vertices"].append({"_id": "a", "name": "Replacement"})
        with self.assertRaisesRegex(ValueError, "duplicate local"):
            lifecycle_rows(root)
        region["vertices"].pop()
        region["transitions"][0]["name"] = " "
        with self.assertRaisesRegex(ValueError, "missing a display label"):
            lifecycle_rows(root)
