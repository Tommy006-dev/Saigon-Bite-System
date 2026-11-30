# UC4 UI Design & SSD Traceability (Author: 524H0127 — Nguyen Hoang Phu Thinh)

## SSD-to-UI Mapping

| SSD System Message | UI Screen & Widget | Displayed Output / Feedback |
| :--- | :--- | :--- |
| `openReportsDashboard()` -> `displayReportFilters(hubs, reportTypes)` | **Management Reports Dashboard** (`views/saigonbite_ofdh.html` — Tab 4): Report Type selector, Target Hub dropdown, Date From / Date To pickers | Pre-populated hub filter options + report category selector |
| `generateReport(reportType, hubId, dateFrom, dateTo)` -> `displayReportSummary(reportKPIs, hubBreakdown)` | **Generate Report** button -> 4 Executive KPI Cards + Hub Performance Breakdown table + Saved Snapshot History | Total Orders, Net Revenue, Acceptance Rate %, Avg Delivery Time + per-hub breakdown without customer PII (NFR3) |
| `displayError('Start date must precede end date')` | Validation Alert Banner | Red warning banner blocking invalid date range |

## Artifacts

- **Structural Wireframe**: `uc4_wireframe.png`
- **Working Prototype Screenshot**: `uc4_prototype_screenshot.png`
- **Interactive Prototype File**: `../../views/saigonbite_ofdh.html`
- **Python Boundary Class**: `ManagementReportView` in `../../views/views.py`
