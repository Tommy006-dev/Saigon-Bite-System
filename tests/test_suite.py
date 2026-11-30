"""
Automated Post-Condition & Boundary Test Suite for SaigonBite OFDH Subsystem
Covers all 11 Test Cases (T-01 through T-11) defined in Section 5.1 of BRS & SRS:
- UC1: Track an order (T-01, T-02) — Author: 524H0129 (Phung Mau Tien)
- UC2: Confirm or reject an incoming order (T-03, T-04, T-05) — Author: 524H0129 (Phung Mau Tien)
- UC3: Manage vouchers (T-06, T-07, T-08) — Author: 524H0127 (Nguyen Hoang Phu Thinh)
- UC4: Produce management reports (T-09, T-10, T-11) — Author: 524H0127 (Nguyen Hoang Phu Thinh)

Run from project root:
    python -m unittest tests/test_suite.py -v
"""

import os
import pathlib
import sqlite3
import tempfile
import time
import unittest

from controllers.controllers import (
    KitchenOrderController,
    OrderTrackingController,
    ReportController,
    VoucherController,
)
from dao.daos import (
    HubDAO,
    OrderDAO,
    OrderStatusHistoryDAO,
    ReportDAO,
    VoucherDAO,
)
from database.init_db import init_database

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
SQL_SEED_PATH = str(BASE_DIR / "database" / "schema_and_seed.sql")


class SaigonBitePostConditionTestSuite(unittest.TestCase):
    """Isolated post-condition verification suite running against a fresh SQLite 3 seed DB per test."""

    def setUp(self) -> None:
        fd, self.temp_db_path = tempfile.mkstemp(suffix=".db", prefix="saigonbite_test_")
        os.close(fd)
        # Initialize fresh schema and seed dataset silently for each test
        sql_script = pathlib.Path(SQL_SEED_PATH).read_text(encoding="utf-8")
        with sqlite3.connect(self.temp_db_path) as conn:
            conn.executescript(sql_script)

        self.order_dao = OrderDAO(self.temp_db_path)
        self.history_dao = OrderStatusHistoryDAO(self.temp_db_path)
        self.hub_dao = HubDAO(self.temp_db_path)
        self.voucher_dao = VoucherDAO(self.temp_db_path)
        self.report_dao = ReportDAO(self.temp_db_path)

        self.uc1_ctrl = OrderTrackingController(self.order_dao, self.history_dao, self.hub_dao)
        self.uc2_ctrl = KitchenOrderController(self.order_dao, self.hub_dao, self.history_dao)
        self.uc3_ctrl = VoucherController(self.voucher_dao)
        self.uc4_ctrl = ReportController(self.report_dao, self.hub_dao)

    def tearDown(self) -> None:
        if os.path.exists(self.temp_db_path):
            try:
                os.remove(self.temp_db_path)
            except OSError:
                pass

    # =========================================================================
    # UC1: Track an order (Author: 524H0129)
    # =========================================================================
    def test_T01_uc1_track_valid_order(self) -> None:
        """T-01 (UC1 - 524H0129): Valid Order ID returns status, items, breakdown & history without mutating DB."""
        start = time.perf_counter()
        result = self.uc1_ctrl.track_order("SB-882391")
        elapsed = time.perf_counter() - start

        self.assertLess(elapsed, 2.0, "NFR1: Lookup latency must be < 2.0 seconds.")
        self.assertEqual(result["order"].order_id, "SB-882391")
        self.assertEqual(result["order"].current_status, "Placed")
        self.assertEqual(result["order"].total_amount, 135000.0)
        self.assertEqual(result["hub"].hub_id, "HUB-Q1")
        self.assertEqual(len(result["items"]), 2)
        self.assertEqual(len(result["history"]), 1)
        self.assertEqual(result["history"][0].status, "Placed")

    def test_T02_uc1_track_nonexistent_order(self) -> None:
        """T-02 (UC1 E1 - 524H0129): Invalid/non-existent Order ID raises clean ValueError."""
        with self.assertRaises(ValueError) as ctx:
            self.uc1_ctrl.track_order("SB-000000")
        self.assertIn("Order ID SB-000000 not found.", str(ctx.exception))

    # =========================================================================
    # UC2: Confirm or reject an incoming order (Author: 524H0129)
    # =========================================================================
    def test_T03_uc2_confirm_placed_order(self) -> None:
        """T-03 (UC2 Post-condition 1a - 524H0129): Confirming 'Placed' order updates status, increments hub load +1, and logs history."""
        ok = self.uc2_ctrl.confirm_order("SB-882392", "Chef_An")
        self.assertTrue(ok)

        updated_order = self.order_dao.find_by_id("SB-882392")
        updated_hub = self.hub_dao.find_by_id("HUB-Q1")
        logs = self.history_dao.find_by_order_id("SB-882392")

        self.assertEqual(updated_order.current_status, "Kitchen Confirmed")
        self.assertEqual(updated_hub.active_order_count, 15)
        self.assertEqual(logs[-1].status, "Kitchen Confirmed")
        self.assertEqual(logs[-1].changed_by, "Chef_An")

    def test_T04_uc2_reject_placed_order_with_reason(self) -> None:
        """T-04 (UC2 Post-condition 1b / E1 - 524H0129): Rejecting 'Placed' order sets 'Rejected' with reason; hub load unchanged."""
        ok = self.uc2_ctrl.reject_order("SB-882393", "Ingredient Out of Stock", "Chef_An")
        self.assertTrue(ok)

        updated_order = self.order_dao.find_by_id("SB-882393")
        hub = self.hub_dao.find_by_id("HUB-Q1")
        logs = self.history_dao.find_by_order_id("SB-882393")

        self.assertEqual(updated_order.current_status, "Rejected")
        self.assertEqual(hub.active_order_count, 14)
        self.assertEqual(logs[-1].status, "Rejected")
        self.assertEqual(logs[-1].remarks, "Ingredient Out of Stock")

    def test_T05_uc2_block_confirm_when_hub_full(self) -> None:
        """T-05 (UC2 E2 - 524H0129): Hub at maximum capacity (20/20 Busy) blocks confirmation."""
        with self.assertRaises(ValueError) as ctx:
            self.uc2_ctrl.confirm_order("SB-882394", "Chef_An")
        self.assertIn("Hub HUB-Q3 has reached maximum capacity (20).", str(ctx.exception))

        unchanged_order = self.order_dao.find_by_id("SB-882394")
        self.assertEqual(unchanged_order.current_status, "Placed")

    # =========================================================================
    # UC3: Manage vouchers (Author: 524H0127)
    # =========================================================================
    def test_T06_uc3_create_valid_voucher(self) -> None:
        """T-06 (UC3 Create - 524H0127): Valid new promotional voucher is persisted in Active state."""
        created = self.uc3_ctrl.create_voucher(
            {
                "voucher_code": "WELCOME50",
                "discount_type": "FIXED",
                "discount_value": 50000,
                "min_order_amount": 150000,
                "usage_limit": 100,
                "valid_from": "2026-11-01",
                "valid_to": "2026-12-31",
            }
        )
        self.assertTrue(created.is_active)
        self.assertEqual(created.used_count, 0)

        persisted = self.voucher_dao.find_by_code("WELCOME50")
        self.assertIsNotNone(persisted)
        self.assertTrue(persisted.is_active)
        self.assertIn("WELCOME50", [v.voucher_code for v in self.uc3_ctrl.list_vouchers()])

    def test_T07_uc3_update_existing_voucher(self) -> None:
        """T-07 (UC3 E1 Update - 524H0127): Existing voucher attributes are updated and rule-validated."""
        ok = self.uc3_ctrl.update_voucher(
            "SGBITE20",
            {
                "discount_value": 25.0,
                "usage_limit": 80,
                "valid_to": "2027-01-31",
            },
        )
        self.assertTrue(ok)

        updated = self.voucher_dao.find_by_code("SGBITE20")
        self.assertEqual(updated.discount_value, 25.0)
        self.assertEqual(updated.usage_limit, 80)
        self.assertEqual(updated.valid_to, "2027-01-31")

    def test_T08_uc3_validation_and_archive_voucher(self) -> None:
        """T-08 (UC3 E2 & E3 - 524H0127): Duplicate code & invalid dates blocked; archiving soft-deletes without breaking FK."""
        # (1) Duplicate code blocked
        with self.assertRaises(ValueError) as dup_ctx:
            self.uc3_ctrl.create_voucher(
                {
                    "voucher_code": "SGBITE20",
                    "discount_type": "PERCENT",
                    "discount_value": 15,
                    "min_order_amount": 50000,
                    "usage_limit": 50,
                    "valid_from": "2026-11-01",
                    "valid_to": "2026-12-31",
                }
            )
        self.assertIn("already exists", str(dup_ctx.exception))

        # (2) Reversed date range blocked
        with self.assertRaises(ValueError):
            self.uc3_ctrl.create_voucher(
                {
                    "voucher_code": "BADDATE10",
                    "discount_type": "PERCENT",
                    "discount_value": 10,
                    "min_order_amount": 50000,
                    "usage_limit": 50,
                    "valid_from": "2026-12-31",
                    "valid_to": "2026-11-01",
                }
            )

        # (3) Soft-delete archive preserves historical order FK integrity
        archived_ok = self.uc3_ctrl.archive_voucher("SGBITE20")
        self.assertTrue(archived_ok)
        archived_voucher = self.voucher_dao.find_by_code("SGBITE20")
        self.assertIsNotNone(archived_voucher)
        self.assertFalse(archived_voucher.is_active)
        linked_order = self.order_dao.find_by_id("SB-882391")
        self.assertEqual(linked_order.voucher_code, "SGBITE20")

    # =========================================================================
    # UC4: Produce management reports (Author: 524H0127)
    # =========================================================================
    def test_T09_uc4_generate_sales_report_and_mask_pii(self) -> None:
        """T-09 (UC4 Post-condition 1 & 2 + NFR3 - 524H0127): Valid date range computes KPIs, masks PII, and saves snapshot."""
        report, breakdown = self.uc4_ctrl.generate_report("SALES", "ALL", "2026-11-01", "2026-11-30")

        self.assertEqual(report.total_orders, 7)
        self.assertEqual(report.confirmed_orders, 2)
        self.assertEqual(report.rejected_orders, 1)
        self.assertEqual(report.compute_acceptance_rate(), 66.67)
        self.assertEqual(report.net_revenue, 310000.0)
        self.assertEqual(report.avg_delivery_mins, 25.0)
        self.assertEqual(len(breakdown), 3)

        # NFR3: Verify zero customer PII in summary and breakdown structures
        summary_dict = report.to_summary_dict()
        for pii_field in ("customer_name", "customer_phone", "delivery_address"):
            self.assertNotIn(pii_field, summary_dict)
            for hub_row in breakdown:
                self.assertNotIn(pii_field, hub_row)

        # Verify snapshot persisted in management_reports
        with sqlite3.connect(self.temp_db_path) as conn:
            saved_count = conn.execute(
                "SELECT COUNT(*) FROM management_reports WHERE report_id = ?",
                (report.report_id,),
            ).fetchone()[0]
        self.assertEqual(saved_count, 1)

    def test_T10_uc4_reject_invalid_date_range(self) -> None:
        """T-10 (UC4 E1 - 524H0127): Start date after end date raises ValueError without saving snapshot."""
        with self.assertRaises(ValueError) as ctx:
            self.uc4_ctrl.generate_report("SALES", "ALL", "2026-12-01", "2026-11-01")
        self.assertIn("date_from cannot be after date_to.", str(ctx.exception))

        with sqlite3.connect(self.temp_db_path) as conn:
            total_snapshots = conn.execute("SELECT COUNT(*) FROM management_reports").fetchone()[0]
        self.assertEqual(total_snapshots, 0)

    def test_T11_uc4_empty_period_returns_zero_metrics(self) -> None:
        """T-11 (UC4 E2 - 524H0127): Empty period returns zero-metric summary cleanly without ZeroDivisionError."""
        report, breakdown = self.uc4_ctrl.generate_report(
            "HUB_WORKLOAD", "ALL", "2025-01-01", "2025-01-31"
        )
        self.assertEqual(report.total_orders, 0)
        self.assertEqual(report.net_revenue, 0.0)
        self.assertEqual(report.compute_acceptance_rate(), 0.0)
        self.assertEqual(report.avg_delivery_mins, 0.0)
        self.assertEqual(len(breakdown), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
