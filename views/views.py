"""
Presentation / Boundary Layer Classes for SaigonBite OFDH Subsystem.
Directly maps to Section III & Section 4.1/4.2 Design Class & Package Diagrams:
- OrderTrackingView & KitchenOrderView (author: 524H0129 - Phung Mau Tien)
- VoucherAdminView & ManagementReportView (author: 524H0127 - Nguyen Hoang Phu Thinh)
"""

from typing import List, Optional, Tuple
from controllers.controllers import (
    KitchenOrderController,
    OrderTrackingController,
    ReportController,
    VoucherController,
)
from domain.entities import Hub, ManagementReport, Order, OrderItem, OrderStatusHistory, Voucher


class OrderTrackingView:
    """UC1 Boundary Class: Customer Order Tracking View (author: 524H0129)."""

    def __init__(self, controller: OrderTrackingController):
        self.controller = controller
        self.current_order_id: str = ""

    def render_tracking_form(self) -> None:
        print("=== SaigonBite OFDH | UC1: Customer Order Tracking ===")

    def get_order_id_input(self, raw_input_id: str) -> str:
        self.current_order_id = raw_input_id.strip().upper()
        return self.current_order_id

    def submit_order_id(self, order_id: str) -> Optional[dict]:
        clean_id = self.get_order_id_input(order_id)
        try:
            result = self.controller.track_order(clean_id)
            self.display_order_details(
                result["order"], result["hub"], result["items"], result["history"]
            )
            return result
        except ValueError as exc:
            self.display_error(str(exc))
            return None

    def display_order_details(
        self,
        order: Order,
        hub: Hub,
        items: List[OrderItem],
        history: List[OrderStatusHistory],
    ) -> None:
        print(f"Order {order.order_id} | Status: {order.current_status} | Hub: {hub.hub_name}")
        for item in items:
            print(f"  - {item.quantity}x {item.dish_name} ({item.brand_name}): {item.line_total():,.0f} VND")
        print(f"Total Amount: {order.total_amount:,.0f} VND")
        for log in history:
            print(f"  * {log.format_log()}")

    def display_error(self, msg: str) -> None:
        print(f"[UC1 Error] {msg}")


class KitchenOrderView:
    """UC2 Boundary Class: Hub Kitchen Incoming Queue View (author: 524H0129)."""

    def __init__(self, controller: KitchenOrderController, selected_hub_id: str = "HUB-Q1"):
        self.controller = controller
        self.selected_hub_id = selected_hub_id

    def display_incoming_queue(self, orders: List[Order], hub: Hub) -> None:
        print(
            f"=== Hub {hub.hub_id} ({hub.hub_name}) | Capacity: "
            f"{hub.active_order_count}/{hub.max_capacity} ({hub.status}) ==="
        )
        for order in orders:
            print(f"  - {order.order_id} | {order.customer_name} | {order.total_amount:,.0f} VND | {order.current_status}")

    def prompt_decision(
        self, action: str, order_id: str, reason: str = ""
    ) -> Tuple[str, str, str]:
        return (action.strip().lower(), order_id.strip().upper(), reason.strip())

    def show_action_result(self, msg: str) -> None:
        print(f"[UC2 Result] {msg}")


class VoucherAdminView:
    """UC3 Boundary Class: Promotional Voucher Console View (author: 524H0127)."""

    def __init__(self, controller: VoucherController, admin_user: str = "Admin_Thinh"):
        self.controller = controller
        self.admin_user = admin_user

    def display_voucher_table(self, vouchers: List[Voucher]) -> None:
        print(f"=== Promotional Vouchers ({len(vouchers)} campaigns) ===")
        for v in vouchers:
            state = "Active" if v.is_active else "Archived"
            print(
                f"  - {v.voucher_code}: {v.discount_type} {v.discount_value} | "
                f"Used {v.used_count}/{v.usage_limit} | {v.valid_from}..{v.valid_to} [{state}]"
            )

    def show_create_form(self, data: dict) -> dict:
        return dict(data)

    def show_message(self, msg: str) -> None:
        print(f"[UC3 Notice] {msg}")


class ManagementReportView:
    """UC4 Boundary Class: Executive Management Reports View (author: 524H0127)."""

    def __init__(self, controller: ReportController, manager_user: str = "Manager_Thinh"):
        self.controller = controller
        self.manager_user = manager_user

    def show_filter_form(self, hubs: List[Hub]) -> dict:
        return {"available_hubs": [h.hub_id for h in hubs]}

    def render_report_dashboard(
        self, report: ManagementReport, breakdown: List[dict]
    ) -> None:
        summary = report.to_summary_dict()
        print(
            f"=== Report {summary['report_id']} ({summary['report_type']}) | "
            f"Orders: {summary['total_orders']} | Net Revenue: {summary['net_revenue']:,.0f} VND | "
            f"Acceptance: {summary['acceptance_rate_pct']}% | Avg Delivery: {summary['avg_delivery_mins']} mins ==="
        )
        for row in breakdown:
            print(
                f"  - {row['hub_id']} ({row['hub_name']}): "
                f"{row['total_orders']} orders, {row['net_revenue']:,.0f} VND"
            )

    def show_alert(self, msg: str) -> None:
        print(f"[UC4 Alert] {msg}")
