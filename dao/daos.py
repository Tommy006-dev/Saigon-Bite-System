import sqlite3
from datetime import datetime
from typing import List, Optional
from domain.entities import (
    Hub, Order, OrderItem, OrderStatusHistory, Voucher, ManagementReport
)


class BaseDAO:
    """Shared SQLite 3 connection helper enforcing foreign keys."""
    def __init__(self, db_path: str = "saigonbite.db"):
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn


class OrderDAO(BaseDAO):
    """Data access for orders and order_items tables (524H0129)."""
    def find_by_id(self, order_id: str) -> Optional[Order]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM orders WHERE order_id = ?", (order_id,)
            ).fetchone()
            return Order(**dict(row)) if row else None

    def find_items_by_order_id(self, order_id: str) -> List[OrderItem]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
            ).fetchall()
            return [OrderItem(**dict(r)) for r in rows]

    def find_pending_by_hub(self, hub_id: str) -> List[Order]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM orders WHERE hub_id = ? AND current_status = 'Placed' "
                "ORDER BY created_at ASC",
                (hub_id,),
            ).fetchall()
            return [Order(**dict(r)) for r in rows]

    def update_status(self, order_id: str, new_status: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE orders SET current_status = ? WHERE order_id = ?",
                (new_status, order_id),
            )
            conn.commit()


class OrderStatusHistoryDAO(BaseDAO):
    """Data access for order_status_history table (524H0129)."""
    def find_by_order_id(self, order_id: str) -> List[OrderStatusHistory]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM order_status_history WHERE order_id = ? "
                "ORDER BY changed_at ASC, history_id ASC",
                (order_id,),
            ).fetchall()
            return [OrderStatusHistory(**dict(r)) for r in rows]

    def insert_log(self, order_id: str, status: str, changed_by: str, remarks: str = "") -> int:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO order_status_history (order_id, status, changed_at, changed_by, remarks) "
                "VALUES (?, ?, ?, ?, ?)",
                (order_id, status, now_str, changed_by, remarks),
            )
            conn.commit()
            return cur.lastrowid


class HubDAO(BaseDAO):
    """Data access for hubs table (524H0129)."""
    def find_all(self) -> List[Hub]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM hubs ORDER BY hub_id ASC").fetchall()
            return [Hub(**dict(r)) for r in rows]

    def find_by_id(self, hub_id: str) -> Optional[Hub]:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM hubs WHERE hub_id = ?", (hub_id,)).fetchone()
            return Hub(**dict(row)) if row else None

    def update_active_count(self, hub_id: str, new_count: int, new_status: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE hubs SET active_order_count = ?, status = ? WHERE hub_id = ?",
                (new_count, new_status, hub_id),
            )
            conn.commit()


class VoucherDAO(BaseDAO):
    """Data access for vouchers table (524H0127)."""
    def find_all(self) -> List[Voucher]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM vouchers ORDER BY is_active DESC, voucher_code ASC"
            ).fetchall()
            return [Voucher(**{**dict(r), "is_active": bool(r["is_active"])}) for r in rows]

    def find_by_code(self, voucher_code: str) -> Optional[Voucher]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM vouchers WHERE voucher_code = ?", (voucher_code,)
            ).fetchone()
            if not row:
                return None
            return Voucher(**{**dict(row), "is_active": bool(row["is_active"])})

    def insert(self, v: Voucher) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO vouchers (voucher_code, discount_type, discount_value, "
                "min_order_amount, usage_limit, used_count, valid_from, valid_to, is_active) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    v.voucher_code, v.discount_type, v.discount_value,
                    v.min_order_amount, v.usage_limit, v.used_count,
                    v.valid_from, v.valid_to, int(v.is_active),
                ),
            )
            conn.commit()

    def update(self, v: Voucher) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE vouchers SET discount_type = ?, discount_value = ?, "
                "min_order_amount = ?, usage_limit = ?, valid_from = ?, valid_to = ? "
                "WHERE voucher_code = ?",
                (
                    v.discount_type, v.discount_value, v.min_order_amount,
                    v.usage_limit, v.valid_from, v.valid_to, v.voucher_code,
                ),
            )
            conn.commit()

    def set_inactive(self, voucher_code: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE vouchers SET is_active = 0 WHERE voucher_code = ?",
                (voucher_code,),
            )
            conn.commit()


class ReportDAO(BaseDAO):
    """Data access for KPI aggregation and management_reports table (524H0127)."""
    def aggregate_order_metrics(self, hub_id: str, date_from: str, date_to: str) -> dict:
        sql = """
            SELECT
                COUNT(order_id) AS total_orders,
                COALESCE(SUM(CASE WHEN current_status IN (
                    'Kitchen Confirmed','Preparing','Ready for Pickup','Out for Delivery','Delivered'
                ) THEN 1 ELSE 0 END), 0) AS confirmed_orders,
                COALESCE(SUM(CASE WHEN current_status = 'Rejected' THEN 1 ELSE 0 END), 0) AS rejected_orders,
                COALESCE(SUM(CASE WHEN current_status = 'Delivered' THEN total_amount ELSE 0 END), 0.0) AS net_revenue,
                COALESCE(ROUND(AVG(CASE WHEN current_status = 'Delivered' THEN delivery_duration_mins END), 2), 0.0) AS avg_delivery_mins
            FROM orders
            WHERE date(created_at) BETWEEN ? AND ?
        """
        params = [date_from, date_to]
        if hub_id and hub_id.upper() != "ALL":
            sql += " AND hub_id = ?"
            params.append(hub_id)

        with self._connect() as conn:
            row = conn.execute(sql, params).fetchone()
            return dict(row)

    def get_hub_breakdown(self, date_from: str, date_to: str) -> List[dict]:
        sql = """
            SELECT
                h.hub_id,
                h.hub_name,
                COUNT(o.order_id) AS total_orders,
                COALESCE(SUM(CASE WHEN o.current_status IN (
                    'Kitchen Confirmed','Preparing','Ready for Pickup','Out for Delivery','Delivered'
                ) THEN 1 ELSE 0 END), 0) AS confirmed_orders,
                COALESCE(SUM(CASE WHEN o.current_status = 'Rejected' THEN 1 ELSE 0 END), 0) AS rejected_orders,
                COALESCE(SUM(CASE WHEN o.current_status = 'Delivered' THEN o.total_amount ELSE 0 END), 0.0) AS net_revenue,
                COALESCE(ROUND(AVG(CASE WHEN o.current_status = 'Delivered' THEN o.delivery_duration_mins END), 2), 0.0) AS avg_delivery_mins
            FROM hubs h
            LEFT JOIN orders o
                ON h.hub_id = o.hub_id
                AND date(o.created_at) BETWEEN ? AND ?
            GROUP BY h.hub_id, h.hub_name
            ORDER BY h.hub_id ASC
        """
        with self._connect() as conn:
            rows = conn.execute(sql, (date_from, date_to)).fetchall()
            return [dict(r) for r in rows]

    def save_report_snapshot(self, r: ManagementReport) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO management_reports (report_id, hub_id, report_type, date_from, date_to, "
                "total_orders, confirmed_orders, rejected_orders, net_revenue, avg_delivery_mins, generated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    r.report_id, r.hub_id, r.report_type, r.date_from, r.date_to,
                    r.total_orders, r.confirmed_orders, r.rejected_orders,
                    r.net_revenue, r.avg_delivery_mins, r.generated_at,
                ),
            )
            conn.commit()