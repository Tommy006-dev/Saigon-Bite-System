from typing import List, Tuple
from domain.entities import Hub, ManagementReport, Voucher
from dao.daos import (
    HubDAO, OrderDAO, OrderStatusHistoryDAO, ReportDAO, VoucherDAO
)


class OrderTrackingController:
    """UC1 Controller: Track an order (author: 524H0129)."""
    def __init__(self, order_dao: OrderDAO, history_dao: OrderStatusHistoryDAO, hub_dao: HubDAO):
        self.order_dao = order_dao
        self.history_dao = history_dao
        self.hub_dao = hub_dao

    def track_order(self, order_id: str) -> dict:
        clean_id = order_id.strip().upper()
        order = self.order_dao.find_by_id(clean_id)
        if not order:
            raise ValueError(f"Order ID {clean_id} not found.")
        hub = self.hub_dao.find_by_id(order.hub_id)
        items = self.order_dao.find_items_by_order_id(order.order_id)
        history = self.history_dao.find_by_order_id(order.order_id)
        return {"order": order, "hub": hub, "items": items, "history": history}


class KitchenOrderController:
    """UC2 Controller: Confirm or reject an incoming order (author: 524H0129)."""
    def __init__(self, order_dao: OrderDAO, hub_dao: HubDAO, history_dao: OrderStatusHistoryDAO):
        self.order_dao = order_dao
        self.hub_dao = hub_dao
        self.history_dao = history_dao

    def get_pending_orders(self, hub_id: str) -> dict:
        hub = self.hub_dao.find_by_id(hub_id)
        if not hub:
            raise ValueError(f"Hub {hub_id} not found.")
        pending = self.order_dao.find_pending_by_hub(hub_id)
        return {"hub": hub, "pending_orders": pending}

    def confirm_order(self, order_id: str, staff_name: str) -> bool:
        order = self.order_dao.find_by_id(order_id.strip().upper())
        if not order:
            raise ValueError(f"Order {order_id} not found.")
        hub = self.hub_dao.find_by_id(order.hub_id)

        # Enforce domain rules on entities before persisting
        order.confirm()
        hub.increment_load()

        self.order_dao.update_status(order.order_id, order.current_status)
        self.hub_dao.update_active_count(hub.hub_id, hub.active_order_count, hub.status)
        self.history_dao.insert_log(
            order.order_id, "Kitchen Confirmed", staff_name, "Confirmed by kitchen"
        )
        return True

    def reject_order(self, order_id: str, reason: str, staff_name: str) -> bool:
        order = self.order_dao.find_by_id(order_id.strip().upper())
        if not order:
            raise ValueError(f"Order {order_id} not found.")

        order.reject(reason)
        self.order_dao.update_status(order.order_id, order.current_status)
        self.history_dao.insert_log(order.order_id, "Rejected", staff_name, reason.strip())
        return True


class VoucherController:
    """UC3 Controller: Manage vouchers (author: 524H0127)."""
    def __init__(self, voucher_dao: VoucherDAO):
        self.voucher_dao = voucher_dao

    def list_vouchers(self) -> List[Voucher]:
        return self.voucher_dao.find_all()

    def create_voucher(self, data: dict) -> Voucher:
        code = data["voucher_code"].strip().upper()
        if self.voucher_dao.find_by_code(code):
            raise ValueError(f"Voucher code {code} already exists.")

        voucher = Voucher(
            voucher_code=code,
            discount_type=data["discount_type"].strip().upper(),
            discount_value=float(data["discount_value"]),
            min_order_amount=float(data.get("min_order_amount", 0.0)),
            usage_limit=int(data.get("usage_limit", 100)),
            used_count=0,
            valid_from=data["valid_from"],
            valid_to=data["valid_to"],
            is_active=True,
        )
        voucher.validate_rules()
        self.voucher_dao.insert(voucher)
        return voucher

    def update_voucher(self, code: str, updates: dict) -> bool:
        clean_code = code.strip().upper()
        voucher = self.voucher_dao.find_by_code(clean_code)
        if not voucher:
            raise ValueError(f"Voucher code {clean_code} not found.")

        if "discount_type" in updates:
            voucher.discount_type = updates["discount_type"].strip().upper()
        if "discount_value" in updates:
            voucher.discount_value = float(updates["discount_value"])
        if "min_order_amount" in updates:
            voucher.min_order_amount = float(updates["min_order_amount"])
        if "usage_limit" in updates:
            voucher.usage_limit = int(updates["usage_limit"])
        if "valid_from" in updates:
            voucher.valid_from = updates["valid_from"]
        if "valid_to" in updates:
            voucher.valid_to = updates["valid_to"]

        voucher.validate_rules()
        self.voucher_dao.update(voucher)
        return True

    def archive_voucher(self, code: str) -> bool:
        clean_code = code.strip().upper()
        voucher = self.voucher_dao.find_by_code(clean_code)
        if not voucher:
            raise ValueError(f"Voucher code {clean_code} not found.")

        voucher.deactivate()
        self.voucher_dao.set_inactive(clean_code)
        return True


class ReportController:
    """UC4 Controller: Produce management reports (author: 524H0127)."""
    VALID_TYPES = ("SALES", "HUB_WORKLOAD", "DELIVERY_PERFORMANCE")

    def __init__(self, report_dao: ReportDAO, hub_dao: HubDAO):
        self.report_dao = report_dao
        self.hub_dao = hub_dao

    def get_available_hubs(self) -> List[Hub]:
        return self.hub_dao.find_all()

    def generate_report(
        self, report_type: str, hub_id: str, date_from: str, date_to: str
    ) -> Tuple[ManagementReport, List[dict]]:
        rtype = report_type.strip().upper()
        if rtype not in self.VALID_TYPES:
            raise ValueError(f"Invalid report_type. Expected one of {self.VALID_TYPES}.")
        if date_from > date_to:
            raise ValueError("date_from cannot be after date_to.")

        metrics = self.report_dao.aggregate_order_metrics(hub_id, date_from, date_to)
        breakdown = self.report_dao.get_hub_breakdown(date_from, date_to)
        report = ManagementReport.from_metrics(rtype, hub_id, date_from, date_to, metrics)
        self.report_dao.save_report_snapshot(report)
        return report, breakdown