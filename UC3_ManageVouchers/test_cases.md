# UC3 Post-Condition Test Cases — Manage Vouchers (Author: 524H0127)

Automated implementation: `tests/test_suite.py` (`test_T06_uc3_create_valid_voucher`, `test_T07_uc3_update_existing_voucher`, `test_T08_uc3_validation_and_archive_voucher`).

| Test ID | Post-Condition / Exception Tested | Input / Test Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T-06** | **Post-condition 1 (Create)**: Valid new promotional voucher is persisted in `'Active'` state. | Call `create_voucher('WELCOME50', FIXED, 50000, min 150000, limit 100, 2026-11-01 to 2026-12-31)`. | Voucher `'WELCOME50'` inserted into `vouchers` with `is_active = 1`, `used_count = 0`; listed in console. | Voucher `'WELCOME50'` created, active, and visible in `list_vouchers()`. | **Pass** |
| **T-07** | **Exception E1 (Update)**: Existing voucher attributes are updated and rule-validated. | Call `update_voucher('SGBITE20', {discount_value: 25, usage_limit: 80, valid_to: '2027-01-31'})`. | `SGBITE20` updates in DB to `discount_value = 25.0`, `usage_limit = 80`, `valid_to = '2027-01-31'`. | Updated attributes persisted accurately in `vouchers` table. | **Pass** |
| **T-08** | **Exception E2 & E3**: Duplicate code & invalid date range blocked; archiving soft-deletes voucher (`is_active = 0`). | (1) Create duplicate `'SGBITE20'`; (2) Create `valid_to < valid_from`; (3) Call `archive_voucher('SGBITE20')`. | (1) Blocked (`'already exists'`); (2) Blocked (invalid date window); (3) `SGBITE20.is_active = False` while row preserved for FK history. | Both invalid requests blocked; `SGBITE20` archived cleanly without breaking `orders` FK. | **Pass** |
