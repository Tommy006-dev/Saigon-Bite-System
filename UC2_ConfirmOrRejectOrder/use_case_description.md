# UC2: Confirm or Reject an Incoming Order (Author: 524H0129 — Phung Mau Tien)

## Fully Developed Use Case Description

| Item | Content |
| :--- | :--- |
| **Use case name** | Confirm or reject an incoming order (author: 524H0129) |
| **Scenario / trigger** | A new order arrives in a hub's queue with status `'Placed'`, and Kitchen Staff must accept or decline it. |
| **Actors** | Primary: Kitchen Staff |
| **Related use cases** | UC1: Track an order; UC4: Produce management reports |
| **Stakeholders and interests** | • **Kitchen Staff**: Wants clear item lists and capacity indicators to avoid kitchen overload.<br>• **Customer**: Wants immediate confirmation or transparent rejection reason. |
| **Pre-conditions** | 1. Kitchen Staff is authenticated for a specific Hub.<br>2. At least one `Order` exists in `'Placed'` status assigned to that Hub. |
| **Post-conditions** | **1a (Confirmed)**: `Order.currentStatus` transitions from `'Placed'` to `'Kitchen Confirmed'`, `Hub.activeOrderCount` increments by 1 (marking `Hub.status = 'Busy'` if reaching `maxCapacity`), and an `OrderStatusHistory` entry is persisted.<br>**1b (Rejected)**: `Order.currentStatus` transitions from `'Placed'` to `'Rejected'`, and an `OrderStatusHistory` entry with the rejection reason is persisted. |
| **Flow of activities** | 1. Kitchen Staff opens the Hub Incoming Orders dashboard (`viewIncomingOrders(hubId)`).<br>2. System retrieves all `'Placed'` orders for that hub and current hub capacity (`returnPendingOrders()`).<br>3. Kitchen Staff inspects dishes, ingredient stock, and active workload.<br>4. Kitchen Staff clicks **Confirm Order** (`confirmOrder(orderId)`).<br>5. System validates hub capacity (`< maxCapacity`), updates `Order.currentStatus` to `'Kitchen Confirmed'`, increments `Hub.activeOrderCount`, inserts an `OrderStatusHistory` log, and refreshes the queue (`returnUpdatedOrder()`). |
| **Exception conditions** | **E1 (Reject Order)**: If an ingredient is out of stock or the hub is overloaded, Kitchen Staff selects a rejection reason and clicks **Reject Order** (`rejectOrder(orderId, reason)`). System sets `Order.currentStatus = 'Rejected'` and logs the reason.<br>**E2 (Hub Capacity Reached)**: If `activeOrderCount >= maxCapacity`, system blocks confirmation and prompts rejection or hub reassignment. |

## Artefact Index in This Folder

- **Modelling Source Files (`models/`)**:
  - `models/uc2_activity_diagram.puml`
  - `models/uc2_ssd.puml`
  - `models/uc2_state_machine.puml`
  - `models/uc2_design_class_diagram.puml`
  - `models/uc2_sequence_diagram.puml`
  - `models/uc2_modified_sequence_diagram.puml`
- **Exported Diagrams (`diagrams/`)**:
  - `diagrams/uc2_activity_diagram.png`
  - `diagrams/uc2_ssd.png`
  - `diagrams/uc2_state_machine.png`
  - `diagrams/uc2_design_class_diagram.png`
  - `diagrams/uc2_sequence_diagram.png`
  - `diagrams/uc2_modified_sequence_diagram.png`
- **OOD CRC Cards**: `crc_cards.md`
- **UI Traceability & Wireframes (`ui/`)**: `ui/ui_design_and_ssd_mapping.md`, `ui/uc2_wireframe.png`, `ui/uc2_prototype_screenshot.png`
- **Post-Condition Test Cases**: `test_cases.md` (executed via `tests/test_suite.py`)
