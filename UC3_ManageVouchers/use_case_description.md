# UC3: Manage Vouchers (Author: 524H0127 — Nguyen Hoang Phu Thinh)

## Fully Developed Use Case Description

| Item | Content |
| :--- | :--- |
| **Use case name** | Manage vouchers (author: 524H0127) |
| **Scenario / trigger** | Administrator needs to create a new promotional voucher, modify an existing campaign, or deactivate/archive an expired code. |
| **Actors** | Primary: Admin; Secondary: System Clock (temporal expiry) |
| **Related use cases** | UC4: Produce management reports (tracks voucher discount impact on net revenue) |
| **Stakeholders and interests** | • **Admin**: Wants full CRUD control over discount rules and usage caps.<br>• **Marketing / Finance**: Wants strict enforcement of minimum order amounts and single-voucher rules. |
| **Pre-conditions** | 1. Administrator is authenticated with Admin privileges.<br>2. Voucher database table is accessible. |
| **Post-conditions** | 1. A new `Voucher` record is created in `'Active'` state, OR an existing `Voucher`'s attributes are updated, OR a `Voucher` is archived/deactivated (`isActive = False`) in the database.<br>2. Updated voucher list is displayed to the Admin. |
| **Flow of activities** | 1. Admin opens the Voucher Management console (`listAllVouchers()`).<br>2. System displays all existing vouchers with usage counts and active status (`displayVoucherList()`).<br>3. Admin clicks **Create Voucher** and enters `voucherCode`, `discountType` (`'PERCENT'` or `'FIXED'`), `discountValue`, `minOrderAmount`, `usageLimit`, `validFrom`, and `validTo` (`createVoucher(...)`).<br>4. System validates code uniqueness, positive discount value, and valid date range.<br>5. System persists the new `Voucher` record with `isActive = True` and confirms creation (`confirmVoucherCreated()`). |
| **Exception conditions** | **E1 (Update Voucher)**: Admin selects an existing voucher and updates `discountValue`, `usageLimit`, or `validTo` (`updateVoucher()`).<br>**E2 (Archive / Deactivate Voucher)**: Admin deactivates a voucher (`archiveVoucher(code)`), setting `isActive = False` so it can no longer be redeemed while preserving historical order FK integrity.<br>**E3 (Validation Failure)**: Duplicate code or `validTo < validFrom` triggers an inline error without saving. |

## Artefact Index in This Folder

- **Modelling Source Files (`models/`)**:
  - `models/uc3_activity_diagram.puml`
  - `models/uc3_ssd.puml`
  - `models/uc3_state_machine.puml`
  - `models/uc3_design_class_diagram.puml`
  - `models/uc3_sequence_diagram.puml`
  - `models/uc3_modified_sequence_diagram.puml`
- **Exported Diagrams (`diagrams/`)**:
  - `diagrams/uc3_activity_diagram.png`
  - `diagrams/uc3_ssd.png`
  - `diagrams/uc3_state_machine.png`
  - `diagrams/uc3_design_class_diagram.png`
  - `diagrams/uc3_sequence_diagram.png`
  - `diagrams/uc3_modified_sequence_diagram.png`
- **OOD CRC Cards**: `crc_cards.md`
- **UI Traceability & Wireframes (`ui/`)**: `ui/ui_design_and_ssd_mapping.md`, `ui/uc3_wireframe.png`, `ui/uc3_prototype_screenshot.png`
- **Post-Condition Test Cases**: `test_cases.md` (executed via `tests/test_suite.py`)
