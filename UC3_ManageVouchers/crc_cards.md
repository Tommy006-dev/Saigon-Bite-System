# UC3 CRC Cards — Manage Vouchers (Author: 524H0127 — Nguyen Hoang Phu Thinh)

| Class Name | Responsibilities | Collaborators |
| :--- | :--- | :--- |
| **`VoucherAdminView` (View)** | • Render list of promotional vouchers and CRUD input forms<br>• Display validation errors or success confirmations | `VoucherController` |
| **`VoucherController` (Controller)** | • Validate uniqueness and business rules<br>• Handle Create, Read, Update, and Archive voucher requests | `VoucherAdminView`, `VoucherDAO`, `Voucher` |
| **`Voucher` (Domain)** | • Store discount parameters, validity dates, usage counters, and active state<br>• Validate discount & date consistency (`validateRules()`, `deactivate()`) | None |
| **`VoucherDAO` (Data Access)** | • Execute SQL `INSERT`, `SELECT`, `UPDATE`, and soft-delete (`is_active = 0`) statements | Database (`vouchers`) |
