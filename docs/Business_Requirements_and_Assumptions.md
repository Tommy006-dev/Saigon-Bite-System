# SaigonBite OFDH — Business Requirements, Vision & Assumption Log

**Course**: Requirements Analysis & Design (RAD) — `Sem01_2627`  
**Team F9**:
- `524H0127` — Nguyen Hoang Phu Thinh (UC3: Manage vouchers, UC4: Produce management reports)
- `524H0129` — Phung Mau Tien (UC1: Track an order, UC2: Confirm or reject an incoming order)

---

## 1. System Vision Summary

SaigonBite operates delivery-only cloud kitchens (*hubs*) across Ho Chi Minh City serving multiple virtual restaurant brands. The **SaigonBite Online Food Delivery Hub Platform (OFDH)** digitizes manual phone/Zalo/paper-board workflows into a centralized platform with:
1. **Real-Time Customer Order Tracking (UC1 — 524H0129)**: Instant Order ID lookup with itemized totals and timestamped status logs.
2. **Capacity-Aware Kitchen Order Intake (UC2 — 524H0129)**: Live hub load tracking (max 20 concurrent active orders per hub) with structured rejection reasons.
3. **Automated Promotional Voucher Governance (UC3 — 524H0127)**: Full CRUD & rule validation (`PERCENT`/`FIXED`, validity window, min order threshold, soft-archive).
4. **Executive Operations Reporting (UC4 — 524H0127)**: Consolidated Sales Revenue, Hub Workload, and Delivery Performance KPI snapshots with customer PII masking (NFR3).

---

## 2. Clarified Assumption Log (Section 1.4.2)

| ID | Assumption | Reason | Confirmed by / Date |
| :--- | :--- | :--- | :--- |
| **A-01** | Each order is assigned a unique alphanumeric identifier (e.g., `SB-882391`) upon submission. | Enables unambiguous order lookup and real-time tracking by customers and kitchen staff. | Lecturer (Client Q&A) / 2026-10-22 |
| **A-02** | Strict state sequence: `Placed -> Kitchen Confirmed (or Rejected) -> Preparing -> Ready for Pickup -> Out for Delivery -> Delivered (or Failed)`. | Prevents invalid state jumps and establishes clear handoff ownership between kitchen and shipper. | Lecturer (Client Q&A) / 2026-10-22 |
| **A-03** | Each hub has a maximum concurrent active order capacity (default: `20` orders); reaching 100% marks the hub `'Busy'`. | Operationalizes the case study's busy-kitchen rule to prevent peak-hour overload. | Lecturer (Client Q&A) / 2026-10-22 |
| **A-04** | At most one voucher may be applied per order, subject to minimum subtotal, active status, usage limit, and valid date range. | Enforces the single-voucher constraint and prevents discount stacking. | Lecturer (Client Q&A) / 2026-10-22 |
| **A-05** | Rejecting an incoming order requires selecting a structured rejection reason (e.g., `Ingredient Out of Stock`, `Kitchen Overloaded`). | Provides transparent customer feedback and categorizes rejections for analytics. | Team F9 Design Assumption / 2026-10-25 |
| **A-06** | Management reports compute net revenue from `'Delivered'` orders, acceptance/rejection ratios per hub, and average pickup-to-delivery minutes. | Defines exact KPI formulas for UC4. | Team F9 Design Assumption / 2026-10-25 |
