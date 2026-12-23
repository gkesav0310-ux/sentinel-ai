
import os

import psycopg
from psycopg.rows import dict_row


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not configured."
        )

    return psycopg.connect(
        database_url,
        row_factory=dict_row
    )


# --------------------------------------------------
# DATABASE SCHEMA
# --------------------------------------------------

SCHEMA_STATEMENTS = [

    """
    CREATE TABLE IF NOT EXISTS customers (
        id BIGSERIAL PRIMARY KEY,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        mobile TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        is_active BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMPTZ DEFAULT NOW(),
        updated_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS staff_users (
        id BIGSERIAL PRIMARY KEY,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'SUPPORT_AGENT'
            CHECK (role IN (
                'ADMIN',
                'SUPPORT_AGENT',
                'ORDER_MANAGER'
            )),
        is_active BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS products (
        id BIGSERIAL PRIMARY KEY,
        sku TEXT NOT NULL UNIQUE,
        product_label TEXT NOT NULL,
        name TEXT NOT NULL,
        description TEXT,
        category TEXT,
        price_aed NUMERIC(10, 2) NOT NULL
            CHECK (price_aed >= 0),
        stock_quantity INTEGER NOT NULL DEFAULT 0
            CHECK (stock_quantity >= 0),
        image_url TEXT,
        is_active BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMPTZ DEFAULT NOW(),
        updated_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS customer_orders (
        id BIGSERIAL PRIMARY KEY,
        order_number TEXT NOT NULL UNIQUE,
        customer_id BIGINT NOT NULL
            REFERENCES customers(id),
        status TEXT NOT NULL DEFAULT 'PLACED',
        subtotal_aed NUMERIC(12, 2) NOT NULL,
        shipping_aed NUMERIC(12, 2) NOT NULL DEFAULT 0,
        total_aed NUMERIC(12, 2) NOT NULL,
        payment_status TEXT NOT NULL DEFAULT 'PENDING',
        shipping_address TEXT,
        expected_delivery DATE,
        created_at TIMESTAMPTZ DEFAULT NOW(),
        updated_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS order_items (
        id BIGSERIAL PRIMARY KEY,
        order_id BIGINT NOT NULL
            REFERENCES customer_orders(id) ON DELETE CASCADE,
        product_id BIGINT NOT NULL
            REFERENCES products(id),
        product_name TEXT NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        unit_price_aed NUMERIC(10, 2) NOT NULL,
        line_total_aed NUMERIC(12, 2) NOT NULL
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS payments (
        id BIGSERIAL PRIMARY KEY,
        order_id BIGINT NOT NULL
            REFERENCES customer_orders(id),
        amount_aed NUMERIC(12, 2) NOT NULL,
        payment_method TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'PENDING',
        reference TEXT UNIQUE,
        created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS refund_requests (
        id BIGSERIAL PRIMARY KEY,
        order_id BIGINT NOT NULL
            REFERENCES customer_orders(id),
        customer_id BIGINT NOT NULL
            REFERENCES customers(id),
        reason TEXT NOT NULL,
        amount_aed NUMERIC(12, 2) NOT NULL,
        status TEXT NOT NULL DEFAULT 'PENDING',
        reviewed_by BIGINT REFERENCES staff_users(id),
        reviewer_notes TEXT,
        requested_at TIMESTAMPTZ DEFAULT NOW(),
        reviewed_at TIMESTAMPTZ
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS order_events (
        id BIGSERIAL PRIMARY KEY,
        order_id BIGINT NOT NULL
            REFERENCES customer_orders(id) ON DELETE CASCADE,
        status TEXT NOT NULL,
        note TEXT,
        updated_by BIGINT REFERENCES staff_users(id),
        created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS audit_logs (
        id BIGSERIAL PRIMARY KEY,
        actor_type TEXT NOT NULL,
        actor_id BIGINT,
        action TEXT NOT NULL,
        entity_type TEXT,
        entity_id TEXT,
        details JSONB DEFAULT '{}'::jsonb,
        created_at TIMESTAMPTZ DEFAULT NOW()
    )
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_customer_orders_customer
    ON customer_orders(customer_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_customer_orders_status
    ON customer_orders(status)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_order_items_order
    ON order_items(order_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_refund_requests_status
    ON refund_requests(status)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_order_events_order
    ON order_events(order_id)
    """
]


# --------------------------------------------------
# INITIAL PRODUCT CATALOGUE
# --------------------------------------------------

INITIAL_PRODUCTS = [
    ('CER-001', 'Glossy Ceramic Floor Tiles', 'Glossy Ceramic Floor Tiles', 'Glossy ceramic tiles suitable for living rooms and indoor flooring.', 'Floor Tiles', 85.0, 100, 'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=85'),
    ('CER-002', 'Matte Ceramic Wall Tiles', 'Matte Ceramic Wall Tiles', 'Elegant matte-finish tiles for bathrooms and kitchen walls.', 'Wall Tiles', 72.0, 100, 'https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=1000&q=85'),
    ('CER-003', 'Wood Effect Ceramic Tiles', 'Wood Effect Ceramic Tiles', 'Wood-inspired ceramic flooring with a natural appearance.', 'Floor Tiles', 110.0, 80, 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=85'),
    ('CER-004', 'Decorative Ceramic Tiles', 'Decorative Ceramic Tiles', 'Patterned decorative tiles for feature walls and interiors.', 'Decorative Tiles', 125.0, 60, 'https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=1000&q=85'),
    ('CER-005', 'Marble Effect Tiles', 'Marble Effect Tiles', 'Premium marble-look ceramic tiles for interior spaces.', 'Premium Tiles', 145.0, 75, 'https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=1000&q=85'),
    ('CER-006', 'Ceramic Wash Basin', 'Ceramic Wash Basin', 'Modern ceramic wash basin for bathroom installations.', 'Sanitaryware', 220.0, 30, 'https://images.unsplash.com/photo-1620626011761-996317b8d101?auto=format&fit=crop&w=1000&q=85'),
    ('CER-007', 'Ceramic Toilet Suite', 'Ceramic Toilet Suite', 'Contemporary ceramic toilet suite for bathrooms.', 'Sanitaryware', 480.0, 25, 'https://images.unsplash.com/photo-1620626011761-996317b8d101?auto=format&fit=crop&w=1000&q=85'),
    ('CER-008', 'Ceramic Kitchen Sink', 'Ceramic Kitchen Sink', 'Durable ceramic kitchen sink with a clean finish.', 'Kitchen Fixtures', 350.0, 20, 'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=85'),
    ('CER-009', 'Countertop Vessel Basin', 'Countertop Vessel Basin', 'Designer countertop ceramic basin for modern bathrooms.', 'Sanitaryware', 295.0, 25, 'https://images.unsplash.com/photo-1600566753190-17f0baa2a6c3?auto=format&fit=crop&w=1000&q=85'),
    ('CER-010', 'Outdoor Anti-Slip Tiles', 'Outdoor Anti-Slip Tiles', 'Textured ceramic tiles suitable for balconies and outdoor spaces.', 'Outdoor Tiles', 95.0, 90, 'https://images.unsplash.com/photo-1600607687644-c7171b42498f?auto=format&fit=crop&w=1000&q=85'),
]


# --------------------------------------------------
# INITIALIZE COMMERCE DATABASE
# --------------------------------------------------


def initialize_commerce_database():

    with get_connection() as conn:

        for statement in SCHEMA_STATEMENTS:
            conn.execute(statement)

        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO products (
                    sku,
                    product_label,
                    name,
                    description,
                    category,
                    price_aed,
                    stock_quantity,
                    image_url
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (sku) DO UPDATE SET
                    product_label = CASE
                        WHEN products.product_label ~ '^Product [0-9]+$'
                        THEN EXCLUDED.product_label
                        ELSE products.product_label
                    END,
                    image_url = COALESCE(NULLIF(products.image_url, ''), EXCLUDED.image_url),
                    updated_at = NOW()
                """,
                INITIAL_PRODUCTS
            )

    print("[SENTINEL] Commerce database initialized.")

