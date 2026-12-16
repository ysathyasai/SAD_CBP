"""Print a text equivalent of the checked-in order state chart."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

MODEL_PATH = Path("diagrams/06_State_Chart_Diagram.mdj")
MACHINE_NAME = "OrderLifecycleStateMachine"


def objects(root):
    pending = [root]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            yield item
            pending.extend(reversed(list(item.values())))
        elif isinstance(item, list):
            pending.extend(reversed(item))


def lifecycle_rows(root):
    machines = [item for item in objects(root)
                if item.get("_type") == "UMLStateMachine" and item.get("name") == MACHINE_NAME]
    if len(machines) != 1:
        raise ValueError("expected one named order state machine")

    regions = machines[0].get("regions", [])
    if len(regions) != 1 or not regions[0].get("vertices"):
        raise ValueError("expected one nonempty order state region")
    region = regions[0]
    vertices = {}
    for vertex in region["vertices"]:
        identifier, name = vertex.get("_id"), vertex.get("name")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("order state is missing a local identifier")
        if identifier in vertices:
            raise ValueError("duplicate local order state identifier")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("order state is missing a display name")
        vertices[identifier] = name
    transitions = region.get("transitions", [])
    if not transitions:
        raise ValueError("order state region has no transitions")
    result = []
    for transition in transitions:
        try:
            name = transition["name"]
            if not isinstance(name, str) or not name.strip():
                raise ValueError("order transition is missing a display label")
            result.append((vertices[transition["source"]["$ref"]], name,
                           vertices[transition["target"]["$ref"]]))
        except KeyError as exc:
            raise ValueError("order transition is missing a label or local endpoint") from exc
    return result


def markdown_cell(text):
    # Keep the generated Markdown as text rather than executable HTML or links.
    escaped = "".join("\\" + ch if ch in "\\`*{}[]<>()#!|_" else ch for ch in text)
    return " ".join(escaped.split())


def render(root):
    rows = lifecycle_rows(root)
    sections = [
        "# YieldGrid order lifecycle",
        "",
        "Text equivalent of the [StarUML state chart](../diagrams/06_State_Chart_Diagram.mdj) and "
        "its [PNG preview](../images/06_State_Chart_Diagram.png).",
        "",
        "These are the transitions drawn in the submitted design. Initial and Final",
        "are diagram markers, not order statuses in the companion application.",
        "Action labels describe movements in the diagram, not public API names or",
        "a guarantee about how the Java implementation enforces runtime rules.",
        "",
        "| From | Diagram action | To |",
        "| --- | --- | --- |",
    ]
    sections.extend("| " + " | ".join(markdown_cell(cell) for cell in row) + " |" for row in rows)
    sections += [
        "",
        "After editing the StarUML state chart, regenerate this page from the repository root:",
        "",
        "```sh",
        "python3 -B scripts/render_order_lifecycle.py --write",
        "```",
        "",
    ]
    return "\n".join(sections)


def write_markdown(target, content):
    temporary = None
    try:
        with NamedTemporaryFile(dir=target.parent, encoding="utf-8", newline="\n",
                                prefix=".order-lifecycle-", delete=False, mode="w") as stream:
            temporary = Path(stream.name)
            stream.write(content)
        temporary.replace(target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="replace docs/order-lifecycle.md after successful generation")
    options = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    try:
        content = render(json.loads((root / MODEL_PATH).read_text(encoding="utf-8")))
        if options.write:
            write_markdown(root / "docs/order-lifecycle.md", content)
        else:
            print(content, end="")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Lifecycle generation failed ({type(exc).__name__}).\n")


if __name__ == "__main__":
    main()
