# UC1 Post-Condition Test Cases — Track an Order (Author: 524H0129)

Automated implementation: `tests/test_suite.py` (`test_T01_uc1_track_valid_order`, `test_T02_uc1_track_nonexistent_order`).

| Test ID | Post-Condition / Exception Tested | Input / Test Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T-01** | **Post-condition 1 & 2**: Valid Order ID returns current status, items, pricing breakdown, and history without mutating DB. | Call `track_order('SB-882391')` or enter `'SB-882391'` in Track Order UI and click **Track Now**. | Returns Order `SB-882391` (`'Placed'`, total `135,000 VND`, `HUB-Q1`), 2 `OrderItem` rows, and 1 `OrderStatusHistory` log; read-only. | Returned exact order summary, 2 items, and 1 history log in < 0.01s; DB unchanged. | **Pass** |
| **T-02** | **Exception E1**: Invalid or non-existent Order ID displays validation alert without crash. | Call `track_order('SB-000000')` or submit `'SB-000000'` in Track Order UI. | Raises `ValueError` / displays red banner: `'Order ID SB-000000 not found.'` | Displayed exact validation message cleanly without crash. | **Pass** |
