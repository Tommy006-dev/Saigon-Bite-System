# UC4: Produce Management Reports (Author: 524H0127 — Nguyen Hoang Phu Thinh)

## Fully Developed Use Case Description

| Item | Content |
| :--- | :--- |
| **Use case name** | Produce management reports (author: 524H0127) |
| **Scenario / trigger** | Operations Manager wants to review sales revenue, hub kitchen workload, or delivery performance over a chosen date range. |
| **Actors** | Primary: Manager; Secondary: System Clock (scheduled daily report) |
| **Related use cases** | UC2: Confirm or reject an incoming order; UC3: Manage vouchers |
| **Stakeholders and interests** | • **Operations Manager**: Wants accurate, real-time KPIs to balance hub staffing and evaluate delivery SLA.<br>• **Executive Board**: Wants visibility into net revenue after voucher discounts. |
| **Pre-conditions** | 1. Manager is authenticated with Manager privileges.<br>2. `orders`, `hubs`, and `order_status_history` tables contain transactional records. |
| **Post-conditions** | 1. System computes aggregated KPIs (`totalOrders`, `confirmedOrders`, `rejectedOrders`, `netRevenue`, `avgDeliveryMins`) for the selected filter criteria without exposing customer PII (NFR3).<br>2. A `ManagementReport` snapshot record is persisted in the database and rendered on screen. |
| **Flow of activities** | 1. Manager opens the Management Reports dashboard (`openReportsDashboard()`).<br>2. System loads available hubs and report categories: `'SALES'`, `'HUB_WORKLOAD'`, `'DELIVERY_PERFORMANCE'` (`displayReportFilters()`).<br>3. Manager selects `reportType`, `hubId` (or `'ALL'`), `dateFrom`, and `dateTo`, and clicks **Generate Report** (`generateReport(...)`).<br>4. System queries `Order` and `Hub` records, calculates KPIs, persists a `ManagementReport` snapshot, and displays summary cards plus a breakdown table (`displayReportSummary()`). |
| **Exception conditions** | **E1 (Invalid Date Range)**: If `dateFrom > dateTo`, system displays `"Start date must precede end date."`<br>**E2 (No Data in Period)**: If zero orders match the selected filters, system displays a zero-metric summary with notice `"No order records found for the selected period."` |

## Artefact Index in This Folder

- **Modelling Source Files (`models/`)**:
  - `models/uc4_activity_diagram.puml`
  - `models/uc4_ssd.puml`
  - `models/uc4_state_machine.puml`
  - `models/uc4_design_class_diagram.puml`
  - `models/uc4_sequence_diagram.puml`
  - `models/uc4_modified_sequence_diagram.puml`
- **Exported Diagrams (`diagrams/`)**:
  - `diagrams/uc4_activity_diagram.png`
  - `diagrams/uc4_ssd.png`
  - `diagrams/uc4_state_machine.png`
  - `diagrams/uc4_design_class_diagram.png`
  - `diagrams/uc4_sequence_diagram.png`
  - `diagrams/uc4_modified_sequence_diagram.png`
- **OOD CRC Cards**: `crc_cards.md`
- **UI Traceability & Wireframes (`ui/`)**: `ui/ui_design_and_ssd_mapping.md`, `ui/uc4_wireframe.png`, `ui/uc4_prototype_screenshot.png`
- **Post-Condition Test Cases**: `test_cases.md` (executed via `tests/test_suite.py`)
