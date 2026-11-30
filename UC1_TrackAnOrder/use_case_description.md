# UC1: Track an Order (Author: 524H0129 — Phung Mau Tien)

## Fully Developed Use Case Description

| Item | Content |
| :--- | :--- |
| **Use case name** | Track an order (author: 524H0129) |
| **Scenario / trigger** | Customer wants to check the real-time preparation and delivery progress of a placed order using its Order ID. |
| **Actors** | Primary: Customer (`LocalCustomer` / `ForeignTourist`) |
| **Related use cases** | UC2: Confirm or reject an incoming order (updates order status displayed during tracking) |
| **Stakeholders and interests** | • **Customer**: Wants accurate, real-time visibility into food preparation and delivery ETA.<br>• **SaigonBite Support**: Wants fewer "where is my order" phone inquiries. |
| **Pre-conditions** | 1. The customer has a valid Order ID generated upon order placement.<br>2. The OFDH tracking service and database are online. |
| **Post-conditions** | 1. The system retrieves and displays the Order's current state (`Placed`, `Kitchen Confirmed`, `Preparing`, `Ready for Pickup`, `Out for Delivery`, `Delivered`, or `Rejected`), item list, and chronological `OrderStatusHistory` logs.<br>2. No persistent data is modified (read-only query). |
| **Flow of activities** | 1. Customer navigates to the Order Tracking view (`openOrderTracking()`).<br>2. System prompts for the Order ID (`promptOrderId()`).<br>3. Customer enters Order ID (e.g., `SB-882391`) and submits (`trackOrder(orderId)`).<br>4. System queries the `Order`, `OrderItem`, `Hub`, and `OrderStatusHistory` records.<br>5. System renders current status badge, hub name, itemized total, and timestamped timeline logs (`displayOrderDetails()`). |
| **Exception conditions** | **E1 (Invalid / Non-existent Order ID)**: If no matching `Order` record exists, the system displays `"Order ID not found. Please verify your code and try again."` and prompts re-entry. |

## Artefact Index in This Folder

- **Modelling Source Files (`models/`)**:
  - `models/uc1_activity_diagram.puml`
  - `models/uc1_ssd.puml`
  - `models/uc1_state_machine.puml`
  - `models/uc1_design_class_diagram.puml`
  - `models/uc1_sequence_diagram.puml`
  - `models/uc1_modified_sequence_diagram.puml`
- **Exported Diagrams (`diagrams/`)**:
  - `diagrams/uc1_activity_diagram.png`
  - `diagrams/uc1_ssd.png`
  - `diagrams/uc1_state_machine.png`
  - `diagrams/uc1_design_class_diagram.png`
  - `diagrams/uc1_sequence_diagram.png`
  - `diagrams/uc1_modified_sequence_diagram.png`
- **OOD CRC Cards**: `crc_cards.md`
- **UI Traceability & Wireframes (`ui/`)**: `ui/ui_design_and_ssd_mapping.md`, `ui/uc1_wireframe.png`, `ui/uc1_prototype_screenshot.png`
- **Post-Condition Test Cases**: `test_cases.md` (executed via `tests/test_suite.py`)
