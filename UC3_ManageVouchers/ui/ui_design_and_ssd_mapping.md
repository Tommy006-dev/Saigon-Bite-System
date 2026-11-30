# UC3 UI Design & SSD Traceability (Author: 524H0127 — Nguyen Hoang Phu Thinh)

## SSD-to-UI Mapping

| SSD System Message | UI Screen & Widget | Displayed Output / Feedback |
| :--- | :--- | :--- |
| `listAllVouchers()` -> `displayVoucherList(vouchers)` | **Voucher Console** (`views/saigonbite_ofdh.html` — Tab 3): Search filter bar + Voucher Campaign Registry table | Full list of active & archived vouchers with usage counters (`12 / 50`) and status badges |
| `createVoucher(...)` / `updateVoucher(...)` | **+ New Voucher** / **Edit** button -> Modal Form (`voucher_code`, `discount_type`, `discount_value`, `min_order_amount`, `usage_limit`, `valid_from`, `valid_to`) | Inline rule validation alert or confirmation toast + refreshed registry row |
| `archiveVoucher(code)` -> `confirmVoucherArchived(code)` | **Deactivate** button on active voucher row | Status badge changes from `Active` to `Archived` (`is_active = 0`) while preserving historical FK integrity |

## Artifacts

- **Structural Wireframe**: `uc3_wireframe.png`
- **Working Prototype Screenshot**: `uc3_prototype_screenshot.png`
- **Interactive Prototype File**: `../../views/saigonbite_ofdh.html`
- **Python Boundary Class**: `VoucherAdminView` in `../../views/views.py`
