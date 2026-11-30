PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS management_reports;
DROP TABLE IF EXISTS order_status_history;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS vouchers;
DROP TABLE IF EXISTS hubs;

CREATE TABLE hubs (
    hub_id              VARCHAR(20)  PRIMARY KEY,
    hub_name            VARCHAR(100) NOT NULL,
    district            VARCHAR(50)  NOT NULL,
    max_capacity        INT          NOT NULL DEFAULT 20 CHECK (max_capacity > 0),
    active_order_count  INT          NOT NULL DEFAULT 0  CHECK (active_order_count >= 0 AND active_order_count <= max_capacity),
    status              VARCHAR(20)  NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'Busy', 'Closed'))
);

CREATE TABLE vouchers (
    voucher_code        VARCHAR(30)   PRIMARY KEY,
    discount_type       VARCHAR(15)   NOT NULL CHECK (discount_type IN ('PERCENT', 'FIXED')),
    discount_value      DECIMAL(10,2) NOT NULL CHECK (discount_value > 0),
    min_order_amount    DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (min_order_amount >= 0),
    usage_limit         INT           NOT NULL DEFAULT 100 CHECK (usage_limit > 0),
    used_count          INT           NOT NULL DEFAULT 0 CHECK (used_count >= 0 AND used_count <= usage_limit),
    valid_from          DATE          NOT NULL,
    valid_to            DATE          NOT NULL,
    is_active           BOOLEAN       NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    CHECK (valid_to >= valid_from)
);

CREATE TABLE orders (
    order_id                VARCHAR(25)   PRIMARY KEY,
    hub_id                  VARCHAR(20)   NOT NULL,
    voucher_code            VARCHAR(30)   NULL,
    customer_name           VARCHAR(100)  NOT NULL,
    customer_phone          VARCHAR(25)   NOT NULL,
    delivery_address        TEXT          NOT NULL,
    subtotal_amount         DECIMAL(10,2) NOT NULL CHECK (subtotal_amount >= 0),
    discount_amount         DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (discount_amount >= 0),
    delivery_fee            DECIMAL(10,2) NOT NULL DEFAULT 15000 CHECK (delivery_fee >= 0),
    total_amount            DECIMAL(10,2) NOT NULL CHECK (total_amount >= 0),
    payment_method          VARCHAR(20)   NOT NULL CHECK (payment_method IN ('Online', 'COD')),
    current_status          VARCHAR(30)   NOT NULL CHECK (
                                current_status IN (
                                    'Placed', 'Kitchen Confirmed', 'Preparing',
                                    'Ready for Pickup', 'Out for Delivery',
                                    'Delivered', 'Rejected', 'Cancelled', 'Failed'
                                )
                            ),
    delivery_duration_mins  INT           NULL CHECK (delivery_duration_mins IS NULL OR delivery_duration_mins >= 0),
    created_at              TIMESTAMP     NOT NULL,
    FOREIGN KEY (hub_id)       REFERENCES hubs(hub_id)            ON UPDATE CASCADE,
    FOREIGN KEY (voucher_code) REFERENCES vouchers(voucher_code)  ON UPDATE CASCADE
);

CREATE TABLE order_items (
    item_id     INTEGER       PRIMARY KEY AUTOINCREMENT,
    order_id    VARCHAR(25)   NOT NULL,
    dish_name   VARCHAR(120)  NOT NULL,
    brand_name  VARCHAR(100)  NOT NULL,
    quantity    INT           NOT NULL CHECK (quantity > 0),
    unit_price  DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

CREATE TABLE order_status_history (
    history_id  INTEGER      PRIMARY KEY AUTOINCREMENT,
    order_id    VARCHAR(25)  NOT NULL,
    status      VARCHAR(30)  NOT NULL,
    changed_at  TIMESTAMP    NOT NULL,
    changed_by  VARCHAR(60)  NOT NULL,
    remarks     VARCHAR(255) NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

CREATE TABLE management_reports (
    report_id          VARCHAR(30)   PRIMARY KEY,
    hub_id             VARCHAR(20)   NULL,
    report_type        VARCHAR(30)   NOT NULL CHECK (report_type IN ('SALES', 'HUB_WORKLOAD', 'DELIVERY_PERFORMANCE')),
    date_from          DATE          NOT NULL,
    date_to            DATE          NOT NULL,
    total_orders       INT           NOT NULL DEFAULT 0,
    confirmed_orders   INT           NOT NULL DEFAULT 0,
    rejected_orders    INT           NOT NULL DEFAULT 0,
    net_revenue        DECIMAL(12,2) NOT NULL DEFAULT 0,
    avg_delivery_mins  DECIMAL(6,2)  NOT NULL DEFAULT 0,
    generated_at       TIMESTAMP     NOT NULL,
    CHECK (date_to >= date_from),
    FOREIGN KEY (hub_id) REFERENCES hubs(hub_id) ON UPDATE CASCADE
);

CREATE INDEX idx_orders_hub_status  ON orders(hub_id, current_status);
CREATE INDEX idx_orders_created_at  ON orders(created_at);
CREATE INDEX idx_items_order_id     ON order_items(order_id);
CREATE INDEX idx_history_order_time ON order_status_history(order_id, changed_at);

INSERT INTO hubs (hub_id, hub_name, district, max_capacity, active_order_count, status) VALUES
('HUB-Q1', 'SaigonBite District 1 Central', 'District 1', 20, 14, 'Open'),
('HUB-Q7', 'SaigonBite Phu My Hung',        'District 7', 15,  6, 'Open'),
('HUB-Q3', 'SaigonBite District 3 Express', 'District 3', 20, 20, 'Busy');

INSERT INTO vouchers (voucher_code, discount_type, discount_value, min_order_amount, usage_limit, used_count, valid_from, valid_to, is_active) VALUES
('SGBITE20', 'PERCENT', 20.00, 100000.00, 50, 12, '2026-10-01', '2026-12-31', 1),
('SUMMER10', 'PERCENT', 10.00,  80000.00, 50, 50, '2026-06-01', '2026-08-31', 0);

INSERT INTO orders (order_id, hub_id, voucher_code, customer_name, customer_phone, delivery_address, 
subtotal_amount, discount_amount, delivery_fee, total_amount, payment_method, current_status, delivery_duration_mins, created_at) VALUES
('SB-882388', 'HUB-Q1', 'SGBITE20', 'Nguyen Thanh Nam', '0903222111', '12 Hai Ba Trung, D1',    200000, 40000, 15000, 175000, 'Online', 'Delivered', 22,   '2026-11-10 12:15:00'),
('SB-882389', 'HUB-Q7', NULL,       'Vo Thi Kim Ngan',  '0918444555', '88 Nguyen Van Linh, D7', 120000,     0, 15000, 135000, 'COD',    'Delivered', 28,   '2026-11-12 18:20:00'),
('SB-882390', 'HUB-Q7', NULL,       'David Miller',     '0987666777', '15 Ton Dat Tien, D7',     80000,     0, 15000,  95000, 'Online', 'Rejected',  NULL, '2026-11-14 19:05:00'),
('SB-882391', 'HUB-Q1', 'SGBITE20', 'Le Minh Anh',      '0909123456', '72 Le Thanh Ton, D1',    150000, 30000, 15000, 135000, 'Online', 'Placed',    NULL, '2026-11-16 11:30:00'),
('SB-882392', 'HUB-Q1', NULL,       'Tran Quoc Bao',    '0912345678', '145 Nguyen Hue, D1',     130000,     0, 10000, 140000, 'COD',    'Placed',    NULL, '2026-11-16 11:34:00'),
('SB-882393', 'HUB-Q1', NULL,       'Pham Thu Ha',      '0938111222', '28 Dong Khoi, D1',        60000,     0, 15000,  75000, 'COD',    'Placed',    NULL, '2026-11-16 11:36:00'),
('SB-882394', 'HUB-Q3', NULL,       'Hoang Gia Huy',    '0977888999', '210 Vo Van Tan, D3',      90000,     0, 15000, 105000, 'Online', 'Placed',    NULL, '2026-11-16 11:40:00');

INSERT INTO order_items (order_id, dish_name, brand_name, quantity, unit_price) VALUES
('SB-882388', 'Cơm Tấm Sườn Bì Chả Đặc Biệt',   'Cơm Tấm Sài Gòn', 2, 100000),
('SB-882389', 'Cơm Cốt Lết Chiên Sốt Mật Ong',  'Bếp Xèo Gâu',     2,  60000),
('SB-882390', 'Phở Bò Sa Tế Cay',               'Phở Sài Gòn',     1,  80000),
('SB-882391', 'Cơm Tấm Sườn Nướng Trứng Ốp La', 'Cơm Tấm Sài Gòn', 1,  85000),
('SB-882391', 'Cơm Thịt Heo Chiên Xù',          'Bếp Xèo Gâu',     1,  65000),
('SB-882392', 'Phở Bò Tái Nạm',                 'Phở Sài Gòn',     2,  65000),
('SB-882393', 'Cơm Gà Xối Mỡ Giòn Rụm',         'Bếp Xèo Gâu',     1,  60000),
('SB-882394', 'Combo Bánh Mì Thịt Nướng',       'Bánh Mì Sài Gòn', 2,  45000);

INSERT INTO order_status_history (order_id, status, changed_at, changed_by, remarks) VALUES
('SB-882388', 'Placed',            '2026-11-10 12:15:00', 'System',    'Order submitted'),
('SB-882388', 'Kitchen Confirmed', '2026-11-10 12:17:00', 'Chef_An',   'Confirmed by kitchen'),
('SB-882388', 'Delivered',         '2026-11-10 12:39:00', 'Shipper_04','Delivered on time'),
('SB-882389', 'Placed',            '2026-11-12 18:20:00', 'System',    'Order submitted'),
('SB-882389', 'Kitchen Confirmed', '2026-11-12 18:22:00', 'Chef_Binh', 'Confirmed by kitchen'),
('SB-882389', 'Delivered',         '2026-11-12 18:50:00', 'Shipper_09','COD cash collected'),
('SB-882390', 'Placed',            '2026-11-14 19:05:00', 'System',    'Order submitted'),
('SB-882390', 'Rejected',          '2026-11-14 19:07:00', 'Chef_Binh', 'Ingredient Out of Stock'),
('SB-882391', 'Placed',            '2026-11-16 11:30:00', 'System',    'Order submitted'),
('SB-882392', 'Placed',            '2026-11-16 11:34:00', 'System',    'Order submitted'),
('SB-882393', 'Placed',            '2026-11-16 11:36:00', 'System',    'Order submitted'),
('SB-882394', 'Placed',            '2026-11-16 11:40:00', 'System',    'Order submitted');