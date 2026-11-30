# UC1 UI Design & SSD Traceability (Author: 524H0129 — Phung Mau Tien)

## SSD-to-UI Mapping

| SSD System Message | UI Screen & Widget | Displayed Output / Feedback |
| :--- | :--- | :--- |
| `openOrderTracking()` / `promptOrderId()` | **Track Order Screen** (`views/saigonbite_ofdh.html` — Tab 1): Order ID input box + quick-select sample chips | Ready prompt for Order ID lookup |
| `trackOrder(orderId)` -> `displayOrderDetails(...)` | **Track Now** button -> Live Fulfilment Progress Stepper + Order Summary Card + Status History Table | 6-stage progress stepper, hub name, itemized bill card, voucher discount, and chronological audit log |
| `displayError('Order ID not found')` | Validation Error Banner | Red alert box displaying `"Order ID <ID> not found."` |

## Artifacts

- **Structural Wireframe**: `uc1_wireframe.png`
- **Working Prototype Screenshot**: `uc1_prototype_screenshot.png`
- **Interactive Prototype File**: `../../views/saigonbite_ofdh.html`
- **Python Boundary Class**: `OrderTrackingView` in `../../views/views.py`
