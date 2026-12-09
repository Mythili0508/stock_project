import sqlite3
from datetime import datetime, timedelta

DB_PATH = "inventory.db"

CREATE_QUERIES = [
    """
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT UNIQUE,
        name TEXT,
        category TEXT,
        unit_price REAL,
        stock INTEGER,
        reorder_threshold INTEGER,
        last_updated TIMESTAMP
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        quantity INTEGER,
        sale_amount REAL,
        sold_at TIMESTAMP,
        FOREIGN KEY(product_id) REFERENCES products(id)
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        contact TEXT,
        email TEXT,
        phone TEXT,
        lead_time_days INTEGER,
        reliability_score REAL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS purchase_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        supplier_id INTEGER,
        quantity INTEGER,
        status TEXT,
        created_at TIMESTAMP,
        reason TEXT,
        estimated_arrival TIMESTAMP,
        FOREIGN KEY(product_id) REFERENCES products(id),
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
    );
    """,
]


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    for q in CREATE_QUERIES:
        conn.execute(q)
    conn.commit()
    conn.close()


def add_product(sku, name, category, unit_price, stock, reorder_threshold):
    conn = get_conn()
    now = datetime.now()
    cursor = conn.execute(
        "INSERT OR IGNORE INTO products (sku, name, category, unit_price, stock, reorder_threshold, last_updated) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (sku, name, category, unit_price, stock, reorder_threshold, now),
    )
    conn.commit()
    nid = cursor.lastrowid
    conn.close()
    return nid


def list_products():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM products ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(product_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_stock(product_id, delta):
    conn = get_conn()
    product = get_product(product_id)
    if not product:
        conn.close()
        return False
    new_stock = max(0, product["stock"] + delta)
    now = datetime.now()
    conn.execute(
        "UPDATE products SET stock=?, last_updated=? WHERE id=?",
        (new_stock, now, product_id),
    )
    conn.commit()
    conn.close()
    return True


def record_sale(product_id, quantity):
    product = get_product(product_id)
    if not product or quantity <= 0:
        return False
    sale_amount = quantity * product["unit_price"]
    conn = get_conn()
    now = datetime.now()
    conn.execute(
        "INSERT INTO sales (product_id, quantity, sale_amount, sold_at) VALUES (?, ?, ?, ?)",
        (product_id, quantity, sale_amount, now),
    )
    conn.commit()
    conn.close()
    update_stock(product_id, -quantity)
    return True


def get_sales_history(product_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM sales WHERE product_id=? ORDER BY sold_at ASC", (product_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_low_stock_products():
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM products WHERE stock <= reorder_threshold ORDER BY stock ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_supplier(name, contact, email, phone, lead_time_days, reliability_score):
    conn = get_conn()
    cursor = conn.execute(
        "INSERT INTO suppliers (name, contact, email, phone, lead_time_days, reliability_score) VALUES (?, ?, ?, ?, ?, ?)",
        (name, contact, email, phone, lead_time_days, reliability_score),
    )
    conn.commit()
    sid = cursor.lastrowid
    conn.close()
    return sid


def list_suppliers():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM suppliers ORDER BY reliability_score DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_purchase_order(product_id, supplier_id, quantity, reason):
    conn = get_conn()
    now = datetime.now()
    supplier = conn.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,)).fetchone()
    lead = supplier["lead_time_days"] if supplier else 7
    eta = now + timedelta(days=lead)
    conn.execute(
        "INSERT INTO purchase_orders (product_id, supplier_id, quantity, status, created_at, reason, estimated_arrival) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (product_id, supplier_id, quantity, "PENDING", now, reason, eta),
    )
    conn.commit()
    conn.close()
    return True


def update_purchase_order_status(order_id, status):
    conn = get_conn()
    now = datetime.now()
    conn.execute(
        "UPDATE purchase_orders SET status=? WHERE id=?",
        (status, order_id),
    )
    conn.commit()
    conn.close()
    return True


def list_purchase_orders():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM purchase_orders ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
