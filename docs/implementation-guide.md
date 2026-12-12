# From the YieldGrid diagrams to the Java application

This repository is the academic design handoff: editable StarUML models, PNG
previews, screenshots and a presentation. It does not contain the runnable
application or a database. To run the companion Java Swing/MySQL app, follow
the [verified implementation README](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/README.md).
Code links below use that revision so this walkthrough and its evidence stay
together.

## Follow one checkout

| Question | Diagram to open | Where to read the implementation |
| --- | --- | --- |
| Who browses crops and places orders? | [Use case](../images/01_Use_Case_Diagram.png) | [Main](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/main/Main.java) starts the login UI; [LoginFrame](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/ui/LoginFrame.java) routes users to their dashboards. |
| What happens when a customer checks out? | [Activity](../images/02_Activity_Diagram.png), [sequence](../images/04_Sequence_Diagram.png) and [communication](../images/05_Communication_Diagram.png) | [CartPanel](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/ui/CartPanel.java) calls [OrderService](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/service/OrderService.java), which groups the orders by farmer. |
| Where do the inventory and order changes commit? | [Class](../images/03_Class_Diagram.png) and [component](../images/07_Component_Diagram.png) | [OrderDAO](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/dao/OrderDAO.java) persists the orders and adjusts inventory within one JDBC transaction. A failed checkout rolls back; the service does not clear the cart before success. |
| What can a farmer do after an order is placed? | [State chart](../images/06_State_Chart_Diagram.png) | [OrderStatus](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/model/OrderStatus.java) lists the states; [OrderService](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/service/OrderService.java) handles status updates. Read the code for the allowed transitions rather than treating a diagram arrow as a promise. |
| What runs on the client and what stores data? | [Deployment](../images/08_Deployment_Diagram.png) | [DBConnection](https://github.com/ysathyasai/Java_CBP/blob/30993ddbbdc8d2f9edebed20ac44ace41cb3cb69/src/yieldgrid/database/DBConnection.java) establishes the JDBC connection and initializes tables. The deployment diagram describes a topology, not a hosted service. |

For the seven design transitions in text form, see the [order lifecycle map](order-lifecycle.md).

These are reading links, not a claim that every model element matches the
implementation. The diagrams describe a design snapshot. For example, the
linked checkout implementation can batch several farmer orders in one
transaction; consult the code rather than inferring one database transaction
per order from the sequence drawing.
