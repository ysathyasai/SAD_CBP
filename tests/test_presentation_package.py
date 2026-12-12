import tempfile
import unittest
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from scripts.check_presentation import CONTENT_TYPE, CT, DECK, P, PKG_R, R, count_slides

ROOT = Path(__file__).resolve().parent.parent


def create_fixture(path, *, slide=True, external=False):
    with ZipFile(path, "w") as deck:
        deck.writestr("[Content_Types].xml", f'<Types xmlns="{CT}"><Override PartName="/ppt/presentation.xml" ContentType="{CONTENT_TYPE}"/></Types>')
        deck.writestr("_rels/.rels", f'<Relationships xmlns="{PKG_R}"><Relationship Id="rA" Type="{R}/officeDocument" Target="ppt/presentation.xml"/></Relationships>')
        deck.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{P}" xmlns:r="{R}"><p:sldIdLst><p:sldId id="256" r:id="rSlide"/></p:sldIdLst></p:presentation>')
        mode = ' TargetMode="External"' if external else ''
        deck.writestr("ppt/_rels/presentation.xml.rels", f'<Relationships xmlns="{PKG_R}"><Relationship Id="rSlide" Type="{R}/slide" Target="slides/slide1.xml"{mode}/></Relationships>')
        if slide:
            deck.writestr("ppt/slides/slide1.xml", "<fixture/>")


class PresentationPackage(unittest.TestCase):
    def test_current_presentation_has_twelve_internal_slides(self):
        self.assertEqual(count_slides(ROOT / DECK), 12)

    def test_missing_or_external_slide_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.pptx"
            create_fixture(path, slide=False)
            with self.assertRaisesRegex(ValueError, "missing internal slide"):
                count_slides(path)
            create_fixture(path, external=True)
            with self.assertRaisesRegex(ValueError, "missing internal slide"):
                count_slides(path)
            create_fixture(path)
            self.assertEqual(count_slides(path), 1)

    def test_non_powerpoint_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "not-a-deck.pptx"
            path.write_bytes(b"not a PowerPoint file")
            with self.assertRaises(BadZipFile):
                count_slides(path)
