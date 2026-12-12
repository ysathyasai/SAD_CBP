import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent


class PrototypeTour(unittest.TestCase):
    def test_tour_links_only_reviewed_screenshots_with_text_descriptions(self):
        guide = ROOT / "docs" / "prototype-tour.md"
        text = guide.read_text(encoding="utf-8")
        links = re.findall(r"\[([^\]]+)\]\((\.\./images/prototype_images/[^)]+\.png)\)", text)
        self.assertEqual(dict(links), {
            "Blank registration form": "../images/prototype_images/Screenshot%202026-10-11%20160813.png",
            "Administrative overview": "../images/prototype_images/Screenshot%202026-10-11%20161426.png",
        })
        for label, link in links:
            with self.subTest(label=label):
                self.assertTrue((guide.parent / unquote(link)).is_file())
                self.assertRegex(text, r"\| \[" + re.escape(label) + r"\].*\| .{35,} \|")
        self.assertIn("not a running", text)
        self.assertIn("(docs/prototype-tour.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
