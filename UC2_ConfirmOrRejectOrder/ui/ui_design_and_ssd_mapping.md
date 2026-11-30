# UC2 UI Design & SSD Traceability (Author: 524H0129 — Phung Mau Tien)

## SSD-to-UI Mapping

| SSD System Message | UI Screen & Widget | Displayed Output / Feedback |
| :--- | :--- | :--- |
| `viewIncomingOrders(hubId)` -> `returnPendingOrders(orders, hubCapacity)` | **Kitchen Queue Screen** (`views/saigonbite_ofdh.html` — Tab 2): Hub dropdown selector, Capacity progress bar, Pending Orders table | Live capacity utilization bar (e.g., `14 / 20 Active Orders (70%)`) + itemized pending queue |
| `confirmOrder(orderId)` -> `returnUpdatedOrder('Kitchen Confirmed', newHubLoad)` | Green **Confirm** button on order row | Queue refreshes immediately, hub active count increments (`15/20`), toast confirmation |
| `rejectOrder(orderId, reason)` -> `returnUpdatedOrder('Rejected', reason)` | Red **Reject** button -> **Reject Order Modal** with structured reason dropdown | Order removed from pending queue, audit reason saved in `order_status_history`, toast feedback |

## Artifacts

- **Structural Wireframe**: `uc2_wireframe.png`
- **Working Prototype Screenshot**: `uc2_prototype_screenshot.png`
- **Interactive Prototype File**: `../../views/saigonbite_ofdh.html`
- **Python Boundary Class**: `KitchenOrderView` in `../../views/views.py`
