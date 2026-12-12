# YieldGrid prototype tour

These are static captures from the academic design bundle, not a running
service. They show the shape of the Swing screens at the time of the prototype;
use the [pinned companion guide](implementation-guide.md) for the application
and its setup.

## Start here

| Screenshot | Text description |
| --- | --- |
| [Blank registration form](../images/prototype_images/Screenshot%202026-10-11%20160813.png) | The screen has fields for name or farm name, username, password, and location or contact number. A role selector is visible, along with a button to create an account and a link back to sign-in. |
| [Administrative overview](../images/prototype_images/Screenshot%202026-10-11%20161426.png) | The default admin screen groups platform counts and gross revenue into a summary. Tabs separate accounts, produce catalog, orders, hierarchy, and the admin profile. These are prototype metrics, not live figures. |

## Role workflows in the prototype

- **Farmer:** The operations center separates produce listings, incoming orders,
  and revenue. Inventory and order lists are distinct views, so editing a
  listing is different from handling an order.
- **Customer:** The marketplace separates browsing produce, the shopping cart,
  and order history. See the [checkout walkthrough](implementation-guide.md#follow-one-checkout)
  for the corresponding design and Java files.
- **Administrator:** The system overview summarizes activity. Account and catalog
  tools are separate from order oversight and the hierarchy view.

This tour links only the two reviewed screenshots above. It does not copy
account details or record values from the other captures, and it is not a
sign-in guide. The underlying academic artifacts have not been changed.
