"""Check local StarUML project and PNG preview pairs without external tools."""

import json
import struct
import sys
import zlib
from pathlib import Path

DIAGRAMS = {
    "01_Use_Case_Diagram": "UMLUseCaseDiagram",
    "02_Activity_Diagram": "UMLActivityDiagram",
    "03_Class_Diagram": "UMLClassDiagram",
    "04_Sequence_Diagram": "UMLSequenceDiagram",
    "05_Communication_Diagram": "UMLCommunicationDiagram",
    "06_State_Chart_Diagram": "UMLStatechartDiagram",
    "07_Component_Diagram": "UMLComponentDiagram",
    "08_Deployment_Diagram": "UMLDeploymentDiagram",
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 8 * 1024 * 1024


def read_asset(path):
    if path.is_symlink():
        raise ValueError("expected a regular repository file")
    with path.open("rb") as source:
        data = source.read(MAX_BYTES + 1)
    if not data or len(data) > MAX_BYTES:
        raise ValueError("file is empty or larger than 8 MiB")
    return data


def valid_model(data, diagram_type):
    root = json.loads(data)
    if not isinstance(root, dict) or root.get("_type") != "Project":
        return False
    nodes = [root]
    while nodes:
        node = nodes.pop()
        if isinstance(node, dict):
            if node.get("_type") == diagram_type:
                return True
            nodes.extend(node.values())
        elif isinstance(node, list):
            nodes.extend(node)
    return False


def valid_png(data):
    if not data.startswith(PNG_SIGNATURE):
        return False
    cursor, first, has_data = len(PNG_SIGNATURE), True, False
    while cursor + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, cursor)
        end = cursor + 12 + size
        if end > len(data):
            return False
        expected = struct.unpack_from(">I", data, end - 4)[0]
        if zlib.crc32(data[cursor + 4:end - 4]) != expected:
            return False
        if first:
            if kind != b"IHDR" or size != 13:
                return False
            width, height = struct.unpack_from(">II", data, cursor + 8)
            if not width or not height:
                return False
        elif kind == b"IHDR":
            return False
        if kind == b"IDAT":
            has_data |= size > 0
        if kind == b"IEND":
            return size == 0 and has_data and end == len(data)
        cursor, first = end, False
    return False


def check_pairs(root):
    errors = []
    for stem, kind in DIAGRAMS.items():
        items = [
            (f"diagrams/{stem}.mdj", lambda data: valid_model(data, kind), f"expected a StarUML Project with {kind}"),
            (f"images/{stem}.png", valid_png, "invalid or incomplete PNG container"),
        ]
        for path, validator, message in items:
            try:
                if not validator(read_asset(root / path)):
                    errors.append(f"{path}: {message}")
            except FileNotFoundError:
                errors.append(f"{path}: missing")
            except (UnicodeError, json.JSONDecodeError, RecursionError):
                errors.append(f"{path}: invalid StarUML JSON")
            except (ValueError, OSError):
                errors.append(f"{path}: unreadable or outside the file-size limit")
    return errors


def main():
    errors = check_pairs(Path(__file__).resolve().parent.parent)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Verified {len(DIAGRAMS)} StarUML and PNG pairs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
