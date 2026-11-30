# UC4 CRC Cards — Produce Management Reports (Author: 524H0127 — Nguyen Hoang Phu Thinh)

| Class Name | Responsibilities | Collaborators |
| :--- | :--- | :--- |
| **`ManagementReportView` (View)** | • Present report filter options (Report Type, Hub, Date Range)<br>• Render KPI cards and hub breakdown tables | `ReportController` |
| **`ReportController` (Controller)** | • Validate date range parameters (`dateFrom <= dateTo`)<br>• Coordinate metric aggregation and report snapshot persistence | `ManagementReportView`, `ReportDAO`, `HubDAO`, `ManagementReport` |
| **`ManagementReport` (Domain)** | • Encapsulate aggregated KPIs (orders, net revenue, acceptance rate, delivery time) | None |
| **`ReportDAO` & `HubDAO` (Data Access)** | • Run SQL `GROUP BY` / `SUM` / `COUNT` / `AVG` aggregation queries across `orders` & `hubs` tables without PII<br>• Persist report snapshot into `management_reports` | Database (`orders`, `hubs`, `management_reports`) |
