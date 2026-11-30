# SaigonBite Online Food Delivery Hub Platform (OFDH)

**Course**: Requirements Analysis & Design (RAD) — `Sem01_2627` | **Team F9**  
**Textbook Methodology**: Satzinger, Jackson & Burd, *Systems Analysis and Design in a Changing World* (7th ed.)

---

## Team Members & Use Case Ownership

| Student ID | Full Name | Role | Owned Use Cases & Folders |
| :--- | :--- | :--- | :--- |
| **`524H0127`** | Nguyen Hoang Phu Thinh | Project Lead, Business & System Analyst, DB & Backend Dev | • [`UC3_ManageVouchers/`](./UC3_ManageVouchers/) — Manage vouchers<br>• [`UC4_ProduceManagementReports/`](./UC4_ProduceManagementReports/) — Produce management reports |
| **`524H0129`** | Phung Mau Tien | Process Modeller, UI/UX Designer, System Analyst & Dev | • [`UC1_TrackAnOrder/`](./UC1_TrackAnOrder/) — Track an order<br>• [`UC2_ConfirmOrRejectOrder/`](./UC2_ConfirmOrRejectOrder/) — Confirm or reject an incoming order |

---

## Repository Directory Structure

Organized in strict accordance with `RAD_Sem01_2627_FinalProject_Requirements_SaigonBite.pdf` (Sections 6, 8, 10) and `TeamF9_BRS_SRS_for_SaigonBite-v4`:

```text
saigonbite/
├── UC1_TrackAnOrder/                  # UC1 artefacts (Author: 524H0129)
│   ├── use_case_description.md        # Fully developed UC description (pre/post-conditions)
│   ├── crc_cards.md                   # OOD CRC cards
│   ├── test_cases.md                  # Post-condition test cases (T-01, T-02)
│   ├── models/                        # PlantUML (.puml) modelling source files
│   ├── diagrams/                      # Exported UML diagrams (.png)
│   └── ui/                            # Wireframe, prototype screenshot & SSD-to-UI mapping
│
├── UC2_ConfirmOrRejectOrder/          # UC2 artefacts (Author: 524H0129)
│   ├── use_case_description.md
│   ├── crc_cards.md
│   ├── test_cases.md                  # Post-condition test cases (T-03, T-04, T-05)
│   ├── models/
│   ├── diagrams/
│   └── ui/
│
├── UC3_ManageVouchers/                # UC3 artefacts (Author: 524H0127)
│   ├── use_case_description.md
│   ├── crc_cards.md
│   ├── test_cases.md                  # Post-condition test cases (T-06, T-07, T-08)
│   ├── models/
│   ├── diagrams/
│   └── ui/
│
├── UC4_ProduceManagementReports/      # UC4 artefacts (Author: 524H0127)
│   ├── use_case_description.md
│   ├── crc_cards.md
│   ├── test_cases.md                  # Post-condition test cases (T-09, T-10, T-11)
│   ├── models/
│   ├── diagrams/
│   └── ui/
│
├── models/                            # Team / Subsystem UML Models
│   ├── source/                        # PlantUML (.puml) sources (Org Chart, Flowchart, Swimlane, UC, Domain, Design, Package, ERD)
│   └── exported/                      # Exported high-res diagrams (.png)
│
├── docs/                              # Team Documentation & Submission Guides
│   ├── Business_Requirements_and_Assumptions.md
│   ├── CRUD_Verification_Matrix.md
│   ├── Contribution_Statement.md
│   ├── Generative_AI_Usage_Log.md
│   ├── Figma_and_UI_Links.md
│   └── Submission_Folder_Guide.md
│
├── views/                             # Layer 1: Presentation Layer (Boundary)
│   ├── views.py                       # OrderTrackingView, KitchenOrderView, VoucherAdminView, ManagementReportView
│   ├── saigonbite_ofdh.html           # Interactive HTML5/CSS3/JS SPA (Live SQLite API + Offline Fallback)
│   └── index.html                     # Root web view alias served by main.py
│
├── controllers/                       # Layer 2: Application Logic Layer (Control)
│   └── controllers.py                 # OrderTrackingController, KitchenOrderController, VoucherController, ReportController
│
├── domain/                            # Layer 3: Domain Entities Layer (Entity)
│   └── entities.py                    # Hub, OrderItem, OrderStatusHistory, Order, Voucher, ManagementReport
│
├── dao/                               # Layer 4: Data Access Layer (SQLite 3 Persistence)
│   └── daos.py                        # BaseDAO, OrderDAO, OrderStatusHistoryDAO, HubDAO, VoucherDAO, ReportDAO
│
├── database/                          # Relational Schema & Seed Data
│   ├── schema_and_seed.sql            # Normalized 6-table SQLite 3 DDL + baseline test dataset
│   └── init_db.py                     # Database initializer script
│
├── tests/                             # Post-Condition Verification Suite
│   └── test_suite.py                  # 11 automated unittest cases (T-01 through T-11)
│
├── main.py                            # Integrated HTTP Server & REST Bridge (http://127.0.0.1:8000)
├── saigonbite.db                      # Embedded SQLite 3 Database
├── Readme.txt                         # Submission link sheet (GitHub, UI/Figma, Google Drive, Video)
└── README.md                          # Repository documentation
```

---

## Deployment & Verification Instructions

**Prerequisites**: Python `3.10+` (uses standard library only — zero external packages required).

```bash
# 1. Initialize and seed the SQLite 3 database (creates saigonbite.db)
python database/init_db.py

# 2. Run the automated post-condition test suite (verifies T-01 through T-11)
python -m unittest tests/test_suite.py -v

# 3. Launch the integrated SaigonBite OFDH web server
python main.py
# Opens http://127.0.0.1:8000 (or open views/saigonbite_ofdh.html directly in Chrome)
```
