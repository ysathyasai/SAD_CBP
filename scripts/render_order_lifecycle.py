"""Print a text equivalent of the checked-in order state chart."""

import json
from pathlib import Path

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
    vertices = {vertex["_id"]: vertex["name"] for vertex in region["vertices"]}
    transitions = region.get("transitions", [])
    if not transitions:
        raise ValueError("order state region has no transitions")
    result = []
    for transition in transitions:
        try:
            result.append((vertices[transition["source"]["$ref"]], transition["name"],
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
        "python3 -B scripts/render_order_lifecycle.py > docs/order-lifecycle.md",
        "```",
        "",
    ]
    return "\n".join(sections)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    print(render(json.loads((root / MODEL_PATH).read_text(encoding="utf-8"))), end="")
