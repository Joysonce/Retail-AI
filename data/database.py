import sqlite3
import os
from pathlib import Path

DB_PATH = Path(__file__).parent / "retail.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        product_id TEXT PRIMARY KEY,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        size TEXT NOT NULL,
        color TEXT NOT NULL,
        store TEXT NOT NULL,
        current_stock INTEGER NOT NULL,
        daily_sales REAL NOT NULL,
        selling_price REAL NOT NULL,
        purchase_price REAL NOT NULL,
        supplier TEXT NOT NULL,
        lead_time_days INTEGER NOT NULL
    );
    """)

    # Create sales history table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id TEXT NOT NULL,
        sale_date DATE NOT NULL,
        quantity INTEGER NOT NULL,
        selling_price REAL NOT NULL,
        total_amount REAL NOT NULL,
        FOREIGN KEY (product_id) REFERENCES products (product_id)
    );
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
