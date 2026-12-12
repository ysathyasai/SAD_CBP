# YieldGrid order lifecycle

Text equivalent of the [StarUML state chart](../diagrams/06_State_Chart_Diagram.mdj) and its [PNG preview](../images/06_State_Chart_Diagram.png).

These are the transitions drawn in the submitted design. Initial and Final
are diagram markers, not order statuses in the companion application.
Action labels describe movements in the diagram, not public API names or
a guarantee about how the Java implementation enforces runtime rules.

| From | Diagram action | To |
| --- | --- | --- |
| Initial | placeOrder\(\) | PENDING |
| PENDING | confirmOrder\(\) | CONFIRMED |
| CONFIRMED | fulfillOrder\(\) | COMPLETED |
| PENDING | cancelPending\(\) | CANCELLED |
| CONFIRMED | rejectOrder\(\) | CANCELLED |
| COMPLETED | archiveOrder\(\) | Final |
| CANCELLED | closeCancelled\(\) | Final |

After editing the StarUML state chart, regenerate this page from the repository root:

```sh
python3 -B scripts/render_order_lifecycle.py > docs/order-lifecycle.md
```
