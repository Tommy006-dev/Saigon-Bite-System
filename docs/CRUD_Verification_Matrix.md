# CRUD Verification Matrix Across Persistent Domain Entities (Section 2.3)

Every persistent domain class in the **SaigonBite Order, Promotion & Reporting Subsystem** (`Order`, `OrderItem`, `OrderStatusHistory`, `Hub`, `Voucher`, `ManagementReport`) is verified across Team F9's portfolio:

| Persistent Domain Class | Database Table | Create (C) | Read / Report (R) | Update (U) | Delete / Archive (D) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`Order`** | `orders` | Upstream *Place an order* flow (`Placed`) | **UC1** (524H0129), **UC2** (524H0129), **UC4** (524H0127) | **UC2** (524H0129 — `Kitchen Confirmed` / `Rejected`) | **UC2** (524H0129 — archived as `Rejected`) |
| **`OrderItem`** | `order_items` | Upstream *Place an order* flow | **UC1** (524H0129), **UC2** (524H0129) | Immutable once submitted | Cascade on `Order` archive |
| **`OrderStatusHistory`** | `order_status_history` | **UC2** (524H0129 — inserts audit log) | **UC1** (524H0129), **UC2** (524H0129), **UC4** (524H0127) | Append-only audit trail | Cascade on `Order` archive |
| **`Hub`** | `hubs` | Admin Hub configuration / seed | **UC1** (524H0129), **UC2** (524H0129), **UC4** (524H0127) | **UC2** (524H0129 — increments `activeOrderCount` & sets `Busy`) | Admin Hub status (`Closed`) |
| **`Voucher`** | `vouchers` | **UC3** (524H0127 — `createVoucher`) | **UC3** (524H0127 — `listVouchers`) | **UC3** (524H0127 — `updateVoucher`) | **UC3** (524H0127 — `archiveVoucher`, sets `is_active = 0`) |
| **`ManagementReport`** | `management_reports` | **UC4** (524H0127 — `generateReport` snapshot) | **UC4** (524H0127 — view saved snapshots) | **UC4** (524H0127 — refresh period metrics) | **UC4** (524H0127 — superseded snapshots archived) |
