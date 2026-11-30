# UC2 CRC Cards — Confirm or Reject an Incoming Order (Author: 524H0129 — Phung Mau Tien)

| Class Name | Responsibilities | Collaborators |
| :--- | :--- | :--- |
| **`KitchenOrderView` (View)** | • Display hub capacity banner and pending (`'Placed'`) orders<br>• Capture Confirm or Reject + Reason actions from Kitchen Staff | `KitchenOrderController` |
| **`KitchenOrderController` (Controller)** | • Orchestrate hub capacity check, order state transition, and audit logging | `KitchenOrderView`, `OrderDAO`, `HubDAO`, `OrderStatusHistoryDAO`, `Order`, `Hub` |
| **`Order` & `Hub` (Domain)** | • Enforce valid state transition (`'Placed'` -> `'Kitchen Confirmed'` / `'Rejected'`)<br>• Enforce hub `maxCapacity` rule | `OrderStatusHistory` |
| **`OrderDAO`, `HubDAO` & `OrderStatusHistoryDAO` (Data Access)** | • Persist updated order status, hub `activeOrderCount` / `status`, and status history row | Database (`orders`, `hubs`, `order_status_history`) |
