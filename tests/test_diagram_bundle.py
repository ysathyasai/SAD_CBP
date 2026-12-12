import json
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from scripts.check_diagram_bundle import DIAGRAMS, PNG_SIGNATURE, check_pairs, valid_model, valid_png


def chunk(kind, content):
    return struct.pack(">I", len(content)) + kind + content + struct.pack(">I", zlib.crc32(kind + content))


class BundleChecks(unittest.TestCase):
    def test_repository_has_all_expected_pairs(self):
        self.assertEqual(len(DIAGRAMS), 8)
        self.assertEqual(check_pairs(Path(__file__).resolve().parent.parent), [])

    def test_missing_asset_names_both_paths(self):
        with tempfile.TemporaryDirectory() as empty:
            errors = check_pairs(Path(empty))
        self.assertEqual(len(errors), 16)
        self.assertIn("images/01_Use_Case_Diagram.png: missing", errors)

    def test_model_requires_expected_diagram_and_project_root(self):
        node = {"_type": "Project", "ownedElements": [{"_type": "UMLModel", "ownedElements": [{"_type": "UMLClassDiagram"}]}]}
        data = json.dumps(node).encode()
        self.assertTrue(valid_model(data, "UMLClassDiagram"))
        self.assertFalse(valid_model(data, "UMLActivityDiagram"))
        self.assertFalse(valid_model(b'{"_type":"UMLClassDiagram"}', "UMLClassDiagram"))

    def test_png_rejects_crc_damage_truncation_and_suffix(self):
        header = chunk(b"IHDR", struct.pack(">II5B", 1, 1, 8, 0, 0, 0, 0))
        pixels = chunk(b"IDAT", zlib.compress(b"\x00\x00"))
        end = chunk(b"IEND", b"")
        good = PNG_SIGNATURE + header + pixels + end
        self.assertTrue(valid_png(good))
        self.assertFalse(valid_png(good[:-1]))
        self.assertFalse(valid_png(good + b"extra"))
        self.assertFalse(valid_png(PNG_SIGNATURE + header + end))
        damaged = bytearray(good)
        damaged[-1] ^= 1
        self.assertFalse(valid_png(damaged))
