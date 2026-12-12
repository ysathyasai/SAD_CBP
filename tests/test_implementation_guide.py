import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE = ROOT / "docs" / "implementation-guide.md"
PIN = "30993ddbbdc8d2f9edebed20ac44ace41cb3cb69"


class ImplementationGuide(unittest.TestCase):
    def test_guide_links_all_eight_local_previews_and_is_discoverable(self):
        text = GUIDE.read_text(encoding="utf-8")
        links = set(re.findall(r"\]\((\.\./images/[^)]+\.png)\)", text))
        self.assertEqual(len(links), 8)
        self.assertTrue(all((GUIDE.parent / link).is_file() for link in links))
        self.assertIn("(docs/implementation-guide.md)", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_companion_links_share_one_verified_revision(self):
        text = GUIDE.read_text(encoding="utf-8")
        targets = re.findall(r"\]\(https://github\.com/ysathyasai/Java_CBP/blob/([^/]+)/([^)]+)\)", text)
        self.assertGreaterEqual(len(targets), 8)
        self.assertEqual({revision for revision, _ in targets}, {PIN})
        self.assertIn((PIN, "README.md"), targets)
        self.assertIn((PIN, "src/yieldgrid/dao/OrderDAO.java"), targets)
        self.assertIn("does not contain the runnable", text)
