import sqlite3
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), 'inventory.db')

from contextlib import contextmanager

def get_connection():
    try:
        return sqlite3.connect(DB_PATH)
    except sqlite3.Error as e:
        logger.error(f"Database connection error: {e}")
        raise

@contextmanager
def get_db_connection():
    """Context manager for safe database connections."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()

def get_product_quantity(name: str):
    """Retrieve quantity for a given product name."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT quantity FROM products WHERE name COLLATE NOCASE = ?", (name,))
        result = cursor.fetchone()
        return result[0] if result else None

def update_product_quantity(name: str, quantity_change: int):
    """Update stock for a product. Returns new quantity or None if product not found."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT quantity FROM products WHERE name COLLATE NOCASE = ?", (name,))
        result = cursor.fetchone()
        
        if not result:
            return None
            
        new_quantity = result[0] + quantity_change
        if new_quantity < 0:
            raise ValueError(f"Insufficient stock. Current: {result[0]}, Tried to reduce by {abs(quantity_change)}")
            
        cursor.execute("UPDATE products SET quantity = ? WHERE name COLLATE NOCASE = ?", (new_quantity, name))
        conn.commit()
        return new_quantity

def get_all_products():
    """Retrieve all products from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name, quantity, price FROM products")
        return cursor.fetchall()

def init_db():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                quantity INTEGER NOT NULL,
                price REAL
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_products_name ON products(name COLLATE NOCASE)')

        
        cursor.execute('SELECT COUNT(*) FROM products')
        if cursor.fetchone()[0] == 0:
            sample_data = [
                ('Laptop', 'High-performance laptop suitable for gaming and professional work. Dual voltage power supply compatible with 110V and 220V.', 10, 1500.0),
                ('Mouse', 'Wireless optical mouse with ergonomic design and USB-C charging.', 50, 45.0),
                ('Keyboard', 'Mechanical keyboard with RGB backlighting, tactile switches, and solid aluminum frame.', 30, 120.0),
                ('Monitor', '27-inch 4K UHD monitor with IPS panel and 144Hz refresh rate.', 15, 350.0),
                ('Headphones', 'Noise-cancelling wireless headphones with 30-hour battery life.', 25, 200.0)
            ]
            cursor.executemany('''
                INSERT INTO products (name, description, quantity, price)
                VALUES (?, ?, ?, ?)
            ''', sample_data)
            logger.info("Sample inventory data inserted successfully.")
            
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

if __name__ == "__main__":
    init_db()
