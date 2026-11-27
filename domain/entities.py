from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Hub:
    """Domain entity representing a SaigonBite cloud-kitchen hub (524H0129)."""
    hub_id: str
    hub_name: str
    district: str
    max_capacity: int = 20
    active_order_count: int = 0
    status: str = "Open"

    def has_capacity(self) -> bool:
        return self.active_order_count < self.max_capacity and self.status != "Closed"

    def increment_load(self) -> None:
        if not self.has_capacity():
            raise ValueError(f"Hub {self.hub_id} has reached maximum capacity ({self.max_capacity}).")
        self.active_order_count += 1
        if self.active_order_count >= self.max_capacity:
            self.status = "Busy"


@dataclass
class OrderItem:
    """Line item belonging to an Order (524H0129)."""
    item_id: Optional[int]
    order_id: str
    dish_name: str
    brand_name: str
    quantity: int
    unit_price: float

    def line_total(self) -> float:
        return round(self.quantity * self.unit_price, 2)


@dataclass
class OrderStatusHistory:
    """Timestamped audit entry for an Order state transition (524H0129)."""
    history_id: Optional[int]
    order_id: str
    status: str
    changed_at: str
    changed_by: str
    remarks: str = ""

    def format_log(self) -> str:
        return f"[{self.changed_at}] {self.status} (by {self.changed_by}) - {self.remarks}"


@dataclass
class Order:
    """Core Order entity enforcing strict status transitions (524H0129)."""
    order_id: str
    hub_id: str
    voucher_code: Optional[str]
    customer_name: str
    customer_phone: str
    delivery_address: str
    subtotal_amount: float
    discount_amount: float
    delivery_fee: float
    total_amount: float
    payment_method: str
    current_status: str
    delivery_duration_mins: Optional[int]
    created_at: str

    def can_confirm(self) -> bool:
        return self.current_status == "Placed"

    def confirm(self) -> None:
        if not self.can_confirm():
            raise ValueError(f"Order {self.order_id} cannot be confirmed from state '{self.current_status}'.")
        self.current_status = "Kitchen Confirmed"

    def reject(self, reason: str) -> None:
        if not self.can_confirm():
            raise ValueError(f"Order {self.order_id} cannot be rejected from state '{self.current_status}'.")
        if not reason or not reason.strip():
            raise ValueError("A structured rejection reason is mandatory.")
        self.current_status = "Rejected"

    def get_summary(self) -> dict:
        return {
            "order_id": self.order_id,
            "hub_id": self.hub_id,
            "customer_name": self.customer_name,
            "subtotal_amount": self.subtotal_amount,
            "discount_amount": self.discount_amount,
            "delivery_fee": self.delivery_fee,
            "total_amount": self.total_amount,
            "payment_method": self.payment_method,
            "current_status": self.current_status,
            "created_at": self.created_at,
        }


@dataclass
class Voucher:
    """Promotional voucher entity with rule validation (524H0127)."""
    voucher_code: str
    discount_type: str
    discount_value: float
    min_order_amount: float
    usage_limit: int
    used_count: int
    valid_from: str
    valid_to: str
    is_active: bool = True

    def validate_rules(self) -> bool:
        if not self.voucher_code or not self.voucher_code.strip():
            raise ValueError("Voucher code cannot be empty.")
        if self.discount_type not in ("PERCENT", "FIXED"):
            raise ValueError("discount_type must be 'PERCENT' or 'FIXED'.")
        if self.discount_value <= 0:
            raise ValueError("discount_value must be greater than 0.")
        if self.discount_type == "PERCENT" and self.discount_value > 100:
            raise ValueError("Percentage discount cannot exceed 100%.")
        if self.min_order_amount < 0 or self.usage_limit <= 0:
            raise ValueError("min_order_amount must be >= 0 and usage_limit > 0.")
        if self.valid_to < self.valid_from:
            raise ValueError("valid_to cannot be earlier than valid_from.")
        return True

    def deactivate(self) -> None:
        self.is_active = False


@dataclass
class ManagementReport:
    """Aggregated executive KPI snapshot entity (524H0127)."""
    report_id: str
    report_type: str
    hub_id: Optional[str]
    date_from: str
    date_to: str
    total_orders: int
    confirmed_orders: int
    rejected_orders: int
    net_revenue: float
    avg_delivery_mins: float
    generated_at: str

    def compute_acceptance_rate(self) -> float:
        decided = self.confirmed_orders + self.rejected_orders
        if decided == 0:
            return 0.0
        return round((self.confirmed_orders / decided) * 100.0, 2)

    def to_summary_dict(self) -> dict:
        return {
            "report_id": self.report_id,
            "report_type": self.report_type,
            "hub_id": self.hub_id or "ALL",
            "date_range": f"{self.date_from} to {self.date_to}",
            "total_orders": self.total_orders,
            "confirmed_orders": self.confirmed_orders,
            "rejected_orders": self.rejected_orders,
            "acceptance_rate_pct": self.compute_acceptance_rate(),
            "net_revenue": self.net_revenue,
            "avg_delivery_mins": self.avg_delivery_mins,
            "generated_at": self.generated_at,
        }

    @classmethod
    def from_metrics(
        cls,
        report_type: str,
        hub_id: Optional[str],
        date_from: str,
        date_to: str,
        metrics: dict,
    ) -> "ManagementReport":
        now = datetime.now()
        report_id = f"RPT-{now.strftime('%Y%m%d-%H%M%S')}"
        return cls(
            report_id=report_id,
            report_type=report_type,
            hub_id=None if (hub_id is None or hub_id.upper() == "ALL") else hub_id,
            date_from=date_from,
            date_to=date_to,
            total_orders=int(metrics.get("total_orders", 0)),
            confirmed_orders=int(metrics.get("confirmed_orders", 0)),
            rejected_orders=int(metrics.get("rejected_orders", 0)),
            net_revenue=float(metrics.get("net_revenue", 0.0)),
            avg_delivery_mins=float(metrics.get("avg_delivery_mins", 0.0)),
            generated_at=now.strftime("%Y-%m-%d %H:%M:%S"),
        )