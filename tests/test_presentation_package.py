import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch
from zipfile import BadZipFile, ZipFile

from scripts import check_presentation
from scripts.check_presentation import CONTENT_TYPE, CT, DECK, P, PKG_R, R, count_slides

ROOT = Path(__file__).resolve().parent.parent


def create_fixture(path, *, slide=True, external=False, slide_xml=None):
    with ZipFile(path, "w") as deck:
        deck.writestr("[Content_Types].xml", f'<Types xmlns="{CT}"><Override PartName="/ppt/presentation.xml" ContentType="{CONTENT_TYPE}"/></Types>')
        deck.writestr("_rels/.rels", f'<Relationships xmlns="{PKG_R}"><Relationship Id="rA" Type="{R}/officeDocument" Target="ppt/presentation.xml"/></Relationships>')
        deck.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{P}" xmlns:r="{R}"><p:sldIdLst><p:sldId id="256" r:id="rSlide"/></p:sldIdLst></p:presentation>')
        mode = ' TargetMode="External"' if external else ''
        deck.writestr("ppt/_rels/presentation.xml.rels", f'<Relationships xmlns="{PKG_R}"><Relationship Id="rSlide" Type="{R}/slide" Target="slides/slide1.xml"{mode}/></Relationships>')
        if slide:
            if slide_xml is None:
                slide_xml = f'<p:sld xmlns:p="{P}"><p:cSld /></p:sld>'
            deck.writestr("ppt/slides/slide1.xml", slide_xml)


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

    def test_declared_slide_must_be_well_formed_slide_xml(self):
        for payload, reason in (
            ("<fixture/>", "unexpected XML root"),
            (f'<p:sld xmlns:p="{P}">', "invalid XML"),
        ):
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "fixture.pptx"
                create_fixture(path, slide_xml=payload)
                with self.assertRaisesRegex(ValueError, reason):
                    count_slides(path)

    def test_non_powerpoint_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "not-a-deck.pptx"
            path.write_bytes(b"not a PowerPoint file")
            with self.assertRaises(BadZipFile):
                count_slides(path)

    def test_cli_explains_expected_failure_without_echoing_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "private-filename.pptx"
            cases = (
                (None, "presentation file was not found"),
                ("<fixture/>", "referenced slide has an unexpected XML root"),
            )
            for xml, reason in cases:
                with self.subTest(reason=reason):
                    if xml is not None:
                        create_fixture(path, slide_xml=xml)
                    errors = io.StringIO()
                    with patch.object(check_presentation, "DECK", str(path)), redirect_stderr(errors):
                        self.assertEqual(check_presentation.main([]), 1)
                    self.assertEqual(errors.getvalue(),
                                     f"Presentation package check failed: {reason}.\n")

    def test_cli_can_check_a_draft_without_replacing_the_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "Draft slides.pptx"
            create_fixture(path)
            original = path.read_bytes()
            script = ROOT / "scripts" / "check_presentation.py"
            result = subprocess.run([sys.executable, "-B", str(script), path.name],
                                    cwd=directory, capture_output=True, text=True, check=True)
            self.assertIn("1 referenced slides", result.stdout)
            self.assertEqual(path.read_bytes(), original)
