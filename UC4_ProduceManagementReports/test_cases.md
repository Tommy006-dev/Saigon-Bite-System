# UC4 Post-Condition Test Cases — Produce Management Reports (Author: 524H0127)

Automated implementation: `tests/test_suite.py` (`test_T09_uc4_generate_sales_report_and_mask_pii`, `test_T10_uc4_reject_invalid_date_range`, `test_T11_uc4_empty_period_returns_zero_metrics`).

| Test ID | Post-Condition / Exception Tested | Input / Test Steps | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T-09** | **Post-condition 1 & 2 + NFR3**: Valid date range computes KPIs, masks customer PII, and saves report snapshot. | Call `generate_report('SALES', 'ALL', '2026-11-01', '2026-11-30')` on seeded DB. | `total_orders=7`, `confirmed=2`, `rejected=1`, `acceptance=66.67%`, `net_revenue=310,000 VND`, `avg_delivery=25.0 mins`; snapshot saved; no phone/address. | Exact KPIs computed, 3-hub breakdown returned without PII, snapshot saved in `management_reports`. | **Pass** |
| **T-10** | **Exception E1**: Start date after end date blocked with validation error. | Call `generate_report('SALES', 'ALL', '2026-12-01', '2026-11-01')`. | Raises `ValueError: 'date_from cannot be after date_to.'`; no snapshot persisted. | Exact validation error raised; `management_reports` remained unchanged. | **Pass** |
| **T-11** | **Exception E2**: Empty period returns zero-metric summary without division-by-zero error. | Call `generate_report('HUB_WORKLOAD', 'ALL', '2025-01-01', '2025-01-31')`. | Returns `total_orders=0`, `net_revenue=0.0`, `acceptance=0.0%`, `avg_delivery=0.0`; UI shows empty-period notice. | Zero-metric summary returned cleanly; empty-period notice rendered in UI. | **Pass** |
