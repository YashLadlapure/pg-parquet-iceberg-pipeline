-- E-commerce OLTP schema: customers, products, orders, order_items.
-- Re-running this file drops and recreates every table.

DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    customer_id   SERIAL PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    city          VARCHAR(80),
    country       VARCHAR(60),
    created_at    TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE products (
    product_id    SERIAL PRIMARY KEY,
    name          VARCHAR(120)   NOT NULL,
    category      VARCHAR(60),
    unit_price    NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0),
    stock         INTEGER        NOT NULL DEFAULT 0 CHECK (stock >= 0),
    created_at    TIMESTAMP      NOT NULL DEFAULT NOW()
);

CREATE TABLE orders (
    order_id      SERIAL PRIMARY KEY,
    customer_id   INTEGER     NOT NULL REFERENCES customers (customer_id) ON DELETE CASCADE,
    status        VARCHAR(20) NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'shipped', 'delivered', 'cancelled')),
    ordered_at    TIMESTAMP   NOT NULL DEFAULT NOW(),
    shipped_at    TIMESTAMP
);

-- unit_price is a snapshot of the product price at order time.
CREATE TABLE order_items (
    item_id       SERIAL PRIMARY KEY,
    order_id      INTEGER        NOT NULL REFERENCES orders (order_id) ON DELETE CASCADE,
    product_id    INTEGER        NOT NULL REFERENCES products (product_id),
    quantity      INTEGER        NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0)
);

CREATE INDEX idx_orders_customer_id     ON orders (customer_id);
CREATE INDEX idx_order_items_order_id   ON order_items (order_id);
CREATE INDEX idx_order_items_product_id ON order_items (product_id);
