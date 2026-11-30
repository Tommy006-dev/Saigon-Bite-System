# UC2 Post-Condition Test Cases — Confirm or Reject an Incoming Order (Author: 524H0129)

Automated implementation: `tests/test_suite.py` (`test_T03_uc2_confirm_placed_order`, `test_T04_uc2_reject_placed_order_with_reason`, `test_T05_uc2_block_confirm_when_hub_full`).

| Test ID | Post-Condition / Exception Tested | Input / Test Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T-03** | **Post-condition 1a**: Confirming a `'Placed'` order sets status to `'Kitchen Confirmed'`, increments hub load +1, and logs history. | Call `confirm_order('SB-882392', 'Chef_An')` at `HUB-Q1` (initial load `14/20`). | Order status becomes `'Kitchen Confirmed'`, `HUB-Q1` `active_order_count = 15`, new `OrderStatusHistory` log persisted. | Status updated to `'Kitchen Confirmed'`; `HUB-Q1` load = `15/20`; history row inserted. | **Pass** |
| **T-04** | **Post-condition 1b / E1**: Rejecting a `'Placed'` order sets status to `'Rejected'` with mandatory reason; hub load unchanged. | Call `reject_order('SB-882393', 'Ingredient Out of Stock', 'Chef_An')`. | Order status becomes `'Rejected'`, `HUB-Q1` load stays `14/20`, `OrderStatusHistory` logs `'Ingredient Out of Stock'`. | Order marked `'Rejected'`; reason recorded in history; hub load stayed `14/20`. | **Pass** |
| **T-05** | **Exception E2**: Hub at maximum capacity (`20/20`) blocks confirmation. | Call `confirm_order('SB-882394', 'Chef_An')` at `HUB-Q3` (`20/20`, status `'Busy'`). | Blocked with `ValueError: 'Hub HUB-Q3 has reached maximum capacity (20).'`; order remains `'Placed'`. | Exact capacity error raised; order `SB-882394` stayed `'Placed'`. | **Pass** |
