import sqlite3
from datetime import datetime, timedelta

DB_PATH = "monitor.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            css_selector TEXT NOT NULL,
            target_price REAL,
            current_price REAL,
            last_check TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            price REAL,
            checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            message TEXT,
            alert_type TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)
    conn.commit()
    conn.close()


def add_product(name, url, css_selector, target_price=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO products (name, url, css_selector, target_price) VALUES (?, ?, ?, ?)",
        (name, url, css_selector, target_price)
    )
    conn.commit()
    product_id = c.lastrowid
    conn.close()
    return product_id


def get_products(status="active"):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE status = ?", (status,))
    products = [dict(row) for row in c.fetchall()]
    conn.close()
    return products


def get_product(product_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = c.fetchone()
    product = dict(row) if row else None
    conn.close()
    return product


def update_price(product_id, price):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().isoformat()
    c.execute(
        "UPDATE products SET current_price = ?, last_check = ? WHERE id = ?",
        (price, now, product_id)
    )
    c.execute(
        "INSERT INTO price_history (product_id, price, checked_at) VALUES (?, ?, ?)",
        (product_id, price, now)
    )
    conn.commit()
    conn.close()


def get_price_history(product_id, days=30):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    since = (datetime.now() - timedelta(days=days)).isoformat()
    c.execute(
        "SELECT price, checked_at FROM price_history WHERE product_id = ? AND checked_at > ? ORDER BY checked_at",
        (product_id, since)
    )
    history = [dict(row) for row in c.fetchall()]
    conn.close()
    return history


def delete_product(product_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM price_history WHERE product_id = ?", (product_id,))
    c.execute("DELETE FROM products WHERE id = ?", (product_id,))
    c.execute("DELETE FROM alerts WHERE product_id = ?", (product_id,))
    conn.commit()
    conn.close()


def add_alert(product_id, message, alert_type="price_drop"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO alerts (product_id, message, alert_type) VALUES (?, ?, ?)",
        (product_id, message, alert_type)
    )
    conn.commit()
    conn.close()


def get_stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM products WHERE status = 'active'")
    active = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM products")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM alerts")
    alerts = c.fetchone()[0]
    conn.close()
    return {"active": active, "total": total, "alerts": alerts}
