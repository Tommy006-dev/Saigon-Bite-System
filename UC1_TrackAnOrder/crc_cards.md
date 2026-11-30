# UC1 CRC Cards — Track an Order (Author: 524H0129 — Phung Mau Tien)

| Class Name | Responsibilities | Collaborators |
| :--- | :--- | :--- |
| **`OrderTrackingView` (View)** | • Render Order ID lookup interface<br>• Capture user input and display status timeline or error alert | `OrderTrackingController` |
| **`OrderTrackingController` (Controller)** | • Validate Order ID format<br>• Coordinate retrieval of `Order`, `Hub`, `OrderItem` list, and `OrderStatusHistory` logs | `OrderTrackingView`, `OrderDAO`, `HubDAO`, `OrderStatusHistoryDAO`, `Order`, `Hub` |
| **`Order`, `Hub` & `OrderStatusHistory` (Domain)** | • Encapsulate order summary, pricing, current state, and chronological status logs | `OrderItem` |
| **`OrderDAO`, `HubDAO` & `OrderStatusHistoryDAO` (Data Access)** | • Execute parameterized `SELECT` queries against SQLite 3 tables | Database (`orders`, `hubs`, `order_items`, `order_status_history`) |
