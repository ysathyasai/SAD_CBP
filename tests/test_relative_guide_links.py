"""Check the inline relative file links in the public design guides."""

import posixpath
import re
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
GUIDES = ("README.md", "docs/implementation-guide.md", "docs/order-lifecycle.md", "docs/prototype-tour.md")
INLINE_LINK = re.compile(r"\]\(\s*(?:<([^<>\n]+)>|([^\s()]+))(?:\s+\"[^\n\"]*\")?\s*\)")


def relative_targets(guide, text):
    for angle_target, simple_target in INLINE_LINK.findall(text):
        link = urlsplit(angle_target or simple_target)
        if link.scheme or link.netloc or not link.path or link.path.startswith("/"):
            continue
        yield posixpath.normpath(posixpath.join(posixpath.dirname(guide), unquote(link.path)))


def exact_path_exists(root, target):
    node = root
    for part in PurePosixPath(target).parts:
        if part == ".." or not node.is_dir():
            return False
        matches = [entry for entry in node.iterdir() if entry.name == part]
        if not matches:
            return False
        node = matches[0]
    return node.exists()


class RelativeGuideLinks(unittest.TestCase):
    def test_repository_guides_link_to_existing_paths(self):
        for guide in GUIDES:
            text = (ROOT / guide).read_text(encoding="utf-8")
            targets = list(relative_targets(guide, text))
            self.assertTrue(targets, f"No relative links parsed in {guide}")
            for target in targets:
                with self.subTest(guide=guide, target=target):
                    self.assertTrue(exact_path_exists(ROOT, target))

    def test_spaces_fragments_and_target_case(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "images").mkdir()
            (root / "images" / "Project View.png").touch()
            text = (
                "[Preview](../images/Project%20View.png#preview)\n"
                "[Angle](<../images/Project View.png>)\n"
                "[Missing](../images/project%20view.png)\n"
                "[External](https://example.com/example.png)\n"
                "[Section](#section)"
            )
            correct = "images/Project View.png"
            incorrect = "images/project view.png"
            self.assertEqual(list(relative_targets("docs/example.md", text)), [correct, correct, incorrect])
            self.assertTrue(exact_path_exists(root, correct))
            self.assertFalse(exact_path_exists(root, incorrect))
            self.assertFalse(exact_path_exists(root, "images/not-present.png"))
