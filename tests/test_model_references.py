import json
import unittest

from scripts.check_diagram_bundle import model_issues, valid_model


def project(*children):
    model = {"_type": "Project", "_id": "root", "ownedElements": [
        {"_type": "UMLClassDiagram", "_id": "diagram", "ownedElements": children}
    ]}
    return json.dumps(model).encode()


class ModelReferences(unittest.TestCase):
    def test_forward_and_repeated_references_are_valid(self):
        data = project({"$ref": "class"}, {"$ref": "class"}, {"_id": "class"}, {"$ref": "root"})
        self.assertTrue(valid_model(data, "UMLClassDiagram"))

    def test_duplicate_and_dangling_references_are_distinct_errors(self):
        data = project({"_id": "diagram"}, {"$ref": "missing"}, {"$ref": "missing"})
        self.assertEqual(model_issues(data, "UMLClassDiagram"), [
            "1 duplicate object IDs", "1 unresolved reference targets"
        ])
        self.assertFalse(valid_model(data, "UMLClassDiagram"))

    def test_malformed_ids_and_references_are_rejected_without_echoing_values(self):
        data = project({"_id": []}, {"_id": " "}, {"$ref": None}, {"$ref": ""})
        self.assertEqual(model_issues(data, "UMLClassDiagram"), [
            "2 malformed object IDs", "2 malformed internal references"
        ])
