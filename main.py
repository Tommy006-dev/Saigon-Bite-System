#!/usr/bin/env python3
"""
SaigonBite Online Food Delivery Hub Platform (OFDH)
Entry Point & Presentation HTTP Bridge (connects views/index.html to controllers/)
Team F9: 524H0127 (Nguyen Hoang Phu Thinh) & 524H0129 (Phung Mau Tien)

Run from the project root folder:
    python main.py
Then open: http://127.0.0.1:8000
"""

from dataclasses import asdict, is_dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import sqlite3
import sys
from urllib.parse import parse_qs, urlparse
import webbrowser

BASE_DIR = pathlib.Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database.init_db import init_database
from dao.daos import (
    HubDAO,
    OrderDAO,
    OrderStatusHistoryDAO,
    ReportDAO,
    VoucherDAO,
)
from controllers.controllers import (
    KitchenOrderController,
    OrderTrackingController,
    ReportController,
    VoucherController,
)

DB_PATH = str(BASE_DIR / "saigonbite.db")
SQL_FILE = str(BASE_DIR / "database" / "schema_and_seed.sql")


def to_dict(obj):
    """Safely convert a Domain dataclass instance (or dict) to a JSON-serializable dict."""
    if obj is None:
        return None
    return asdict(obj) if is_dataclass(obj) else obj


def locate_index_html() -> pathlib.Path:
    for candidate in (
        BASE_DIR / "views" / "saigonbite_ofdh.html",
        BASE_DIR / "views" / "index.html",
        BASE_DIR / "index.html",
    ):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "Cannot find 'views/saigonbite_ofdh.html' or 'views/index.html'."
    )


def fetch_recent_snapshots(db_path: str, limit: int = 8) -> list:
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM management_reports ORDER BY generated_at DESC, report_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def build_app_context(db_path: str = DB_PATH) -> dict:
    order_dao = OrderDAO(db_path)
    history_dao = OrderStatusHistoryDAO(db_path)
    hub_dao = HubDAO(db_path)
    voucher_dao = VoucherDAO(db_path)
    report_dao = ReportDAO(db_path)
    return {
        "order_dao": order_dao,
        "hub_dao": hub_dao,
        "voucher_dao": voucher_dao,
        "uc1": OrderTrackingController(order_dao, history_dao, hub_dao),
        "uc2": KitchenOrderController(order_dao, hub_dao, history_dao),
        "uc3": VoucherController(voucher_dao),
        "uc4": ReportController(report_dao, hub_dao),
    }


class SaigonBiteHTTPHandler(BaseHTTPRequestHandler):
    ctx = None
    db_path = DB_PATH

    def _send_json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            # Presentation HTML View
            if path in ("/", "/index.html", "/saigonbite_ofdh.html", "/views/saigonbite_ofdh.html"):
                html_bytes = locate_index_html().read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
                return

            # Shared Hub list
            if path == "/api/hubs":
                hubs = self.ctx["uc4"].get_available_hubs()
                self._send_json({"hubs": [to_dict(h) for h in hubs]})
                return

            # UC1: Track an order (524H0129)
            if path == "/api/uc1/track":
                order_id = qs.get("order_id", [""])[0]
                if not order_id.strip():
                    raise ValueError("Please enter an Order ID.")
                res = self.ctx["uc1"].track_order(order_id)
                items = [
                    {**to_dict(i), "line_total": i.line_total() if hasattr(i, "line_total") else i.get("line_total", 0)}
                    for i in res["items"]
                ]
                self._send_json({
                    "order": to_dict(res["order"]),
                    "hub": to_dict(res["hub"]),
                    "items": items,
                    "history": [to_dict(h) for h in res["history"]],
                })
                return

            # UC2: Pending incoming orders for a Hub (524H0129)
            if path == "/api/uc2/pending":
                hub_id = qs.get("hub_id", ["HUB-Q1"])[0]
                res = self.ctx["uc2"].get_pending_orders(hub_id)
                enriched = []
                for order in res["pending_orders"]:
                    o_dict = to_dict(order)
                    items = self.ctx["order_dao"].find_items_by_order_id(o_dict["order_id"])
                    o_dict["items"] = [to_dict(i) for i in items]
                    enriched.append(o_dict)
                self._send_json({
                    "hub": to_dict(res["hub"]),
                    "pending_orders": enriched,
                })
                return

            # UC3: List / search vouchers (524H0127)
            if path == "/api/uc3/vouchers":
                search = qs.get("search", [""])[0].strip().upper()
                vouchers = [to_dict(v) for v in self.ctx["uc3"].list_vouchers()]
                if search:
                    vouchers = [v for v in vouchers if search in v["voucher_code"].upper()]
                self._send_json({"vouchers": vouchers})
                return

            # UC4: Saved management report snapshots (524H0127)
            if path == "/api/uc4/snapshots":
                self._send_json({"snapshots": fetch_recent_snapshots(self.db_path)})
                return

            self._send_json({"error": f"Endpoint not found: {path}"}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Server error: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()

            # UC2: Confirm order (524H0129)
            if path == "/api/uc2/confirm":
                order_id = str(body.get("order_id", "")).strip().upper()
                staff = str(body.get("staff_name", "Chef_An")).strip() or "Chef_An"
                self.ctx["uc2"].confirm_order(order_id, staff)
                order = self.ctx["order_dao"].find_by_id(order_id)
                hub = self.ctx["hub_dao"].find_by_id(order.hub_id)
                self._send_json({
                    "message": f"Order {order_id} confirmed! {hub.hub_id} active load is now {hub.active_order_count}/{hub.max_capacity}.",
                    "order_id": order_id,
                    "new_status": order.current_status,
                    "hub": to_dict(hub),
                })
                return

            # UC2: Reject order (524H0129)
            if path == "/api/uc2/reject":
                order_id = str(body.get("order_id", "")).strip().upper()
                reason = str(body.get("reason", "")).strip()
                staff = str(body.get("staff_name", "Chef_An")).strip() or "Chef_An"
                self.ctx["uc2"].reject_order(order_id, reason, staff)
                self._send_json({
                    "message": f"Order {order_id} rejected (Reason: {reason}).",
                    "order_id": order_id,
                    "new_status": "Rejected",
                })
                return

            # UC3: Create voucher (524H0127)
            if path == "/api/uc3/vouchers":
                voucher = self.ctx["uc3"].create_voucher(body)
                v_dict = to_dict(voucher)
                self._send_json(
                    {"message": f"Voucher {v_dict['voucher_code']} created successfully.", "voucher": v_dict},
                    HTTPStatus.CREATED,
                )
                return

            # UC3: Update voucher (524H0127)
            if path == "/api/uc3/vouchers/update":
                code = str(body.get("voucher_code", "")).strip().upper()
                self.ctx["uc3"].update_voucher(code, body)
                updated = self.ctx["voucher_dao"].find_by_code(code)
                self._send_json({
                    "message": f"Voucher {code} updated successfully.",
                    "voucher": to_dict(updated),
                })
                return

            # UC3: Archive / deactivate voucher (524H0127)
            if path == "/api/uc3/vouchers/archive":
                code = str(body.get("voucher_code", "")).strip().upper()
                self.ctx["uc3"].archive_voucher(code)
                self._send_json({
                    "message": f"Voucher {code} archived (is_active = 0).",
                    "voucher_code": code,
                })
                return

            # UC4: Generate management report (524H0127)
            if path == "/api/uc4/reports":
                report_type = str(body.get("report_type", "SALES"))
                hub_id = str(body.get("hub_id", "ALL"))
                date_from = str(body.get("date_from", ""))
                date_to = str(body.get("date_to", ""))
                if not date_from or not date_to:
                    raise ValueError("Both date_from and date_to are required.")

                report, breakdown = self.ctx["uc4"].generate_report(report_type, hub_id, date_from, date_to)
                if hub_id.upper() != "ALL":
                    breakdown = [row for row in breakdown if row["hub_id"] == hub_id]

                report_dict = report.to_summary_dict()
                report_dict.setdefault("date_from", report.date_from)
                report_dict.setdefault("date_to", report.date_to)
                notice = "No order records found for the selected period." if report.total_orders == 0 else None

                self._send_json({
                    "report": report_dict,
                    "breakdown": breakdown,
                    "snapshots": fetch_recent_snapshots(self.db_path),
                    "notice": notice,
                })
                return

            # Reset demo database to clean seed state
            if path == "/api/reset":
                init_database(self.db_path, SQL_FILE)
                self._send_json({"message": "Demo database reset to clean seeded state."})
                return

            self._send_json({"error": f"Endpoint not found: {path}"}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except sqlite3.IntegrityError as exc:
            self._send_json({"error": f"Database constraint error: {exc}"}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Server error: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def log_message(self, format: str, *args) -> None:
        print(f"[SaigonBite] {self.address_string()} - {format % args}")


def main() -> None:
    # Auto-initialize saigonbite.db on first run if not yet created
    if not pathlib.Path(DB_PATH).exists() or pathlib.Path(DB_PATH).stat().st_size == 0:
        init_database(DB_PATH, SQL_FILE)

    SaigonBiteHTTPHandler.ctx = build_app_context(DB_PATH)
    SaigonBiteHTTPHandler.db_path = DB_PATH

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), SaigonBiteHTTPHandler)
    url = f"http://{host}:{port}"

    print("=" * 66)
    print("  SaigonBite Online Food Delivery Hub Platform (OFDH) - Team F9")
    print(f"  Running at : {url}")
    print(f"  Database   : {DB_PATH}")
    print("  Press Ctrl+C to stop.")
    print("=" * 66)

    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down SaigonBite OFDH server.")
        server.server_close()


if __name__ == "__main__":
    main()
