import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path
from data.database import get_db_connection, init_db

# Deterministic seeding
random.seed(42)

CATEGORIES = {
    "Men's T-Shirts": [
        "Graphic Cotton Tee", "Oversized Solid Crewneck", "Pique Polo Shirt", 
        "Slim Fit Henley", "Striped Casual Tee", "V-Neck Basic Tee", "Drop Shoulder Acid Wash Tee"
    ],
    "Women's Kurtis": [
        "Printed A-Line Kurti", "Anarkali Rayon Kurti", "Cotton Daily Wear Kurti", 
        "Straight Fit Embroidered Kurti", "Short Denim Top Kurti", "Ethnic Flared Tunic", "Floral Block Print Kurti"
    ],
    "Jeans": [
        "Men's Slim Fit Denim", "Men's Relaxed Baggy Jeans", "Women's High-Rise Wide Leg", 
        "Women's Mom Fit Denim", "Men's Tapered Distressed Jeans", "Women's Skinny Stretch Jeans"
    ],
    "Dresses": [
        "Floral Midi Sundress", "Ribbed Bodycon Dress", "Tiered Maxi Dress", 
        "Wrap Front Casual Dress", "Denim Dungaree Dress", "Satin Slip Evening Dress"
    ],
    "Kids Wear": [
        "Boys Graphic Hoodie", "Girls Cotton Printed Frock", "Kids Denim Overalls", 
        "Boys Cargo Shorts", "Girls Leggings Set", "Unisex Toddler Pajama Set"
    ],
    "Footwear": [
        "Chunky White Sneakers", "Canvas Low-Top Shoes", "Casual Slip-On Loafers", 
        "Strappy Heel Sandals", "Comfort Ethnic Mojris", "Running Sport Shoes"
    ],
    "Accessories": [
        "Canvas Tote Bag", "PU Leather Crossbody Bag", "Men's Braided Leather Belt", 
        "Polarized Wayfarer Sunglasses", "Cotton Bucket Hat", "Pack of 3 Ankle Socks"
    ]
}

SIZES = {
    "Men's T-Shirts": ["S", "M", "L", "XL", "XXL"],
    "Women's Kurtis": ["S", "M", "L", "XL", "XXL"],
    "Jeans": ["28", "30", "32", "34", "36"],
    "Dresses": ["XS", "S", "M", "L", "XL"],
    "Kids Wear": ["2-3Y", "4-5Y", "6-7Y", "8-9Y", "10-12Y"],
    "Footwear": ["UK 6", "UK 7", "UK 8", "UK 9", "UK 10"],
    "Accessories": ["Free Size"]
}

COLORS = ["Black", "White", "Navy Blue", "Olive Green", "Crimson Red", "Dusty Pink", "Beige", "Mustard Yellow", "Pastel Lavender", "Charcoal"]

SUPPLIERS = [
    ("Zudio Apparels Ltd", 5),
    ("TexStyle Global", 7),
    ("Urban Stitch Mfg", 4),
    ("Nexus Footwear Co", 10),
    ("Vogue Craft India", 6),
    ("Trendline Garments", 8)
]

PRICE_RANGES = {
    "Men's T-Shirts": (299, 499),
    "Women's Kurtis": (399, 899),
    "Jeans": (699, 1299),
    "Dresses": (799, 1499),
    "Kids Wear": (199, 499),
    "Footwear": (399, 999),
    "Accessories": (99, 399)
}

STORES = ["Zudio Flagship - Indiranagar", "Zudio City Center", "Zudio Forum Mall"]

def seed_database():
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()

    # Clear existing data
    cursor.execute("DELETE FROM sales;")
    cursor.execute("DELETE FROM products;")

    products = []
    product_counter = 1001

    for category, items in CATEGORIES.items():
        price_min, price_max = PRICE_RANGES[category]
        available_sizes = SIZES[category]

        for item_name in items:
            # Create variations (sizes & colors) to ensure 100+ realistic SKUs
            for _ in range(random.randint(2, 4)):
                pid = f"ZUD-{product_counter}"
                product_counter += 1
                size = random.choice(available_sizes)
                color = random.choice(COLORS)
                store = random.choice(STORES)
                
                selling_price = float(random.choice([199, 299, 399, 499, 599, 699, 799, 899, 999, 1199, 1299, 1499]))
                # Clamp within price range for category
                selling_price = max(price_min, min(price_max, selling_price))
                purchase_price = round(selling_price * random.uniform(0.40, 0.55), 2)

                # Stock levels & Daily sales
                # Create a diverse mix: low stock, overstocked, fast movers, slow movers
                stock_type = random.choice(["low", "normal", "overstock", "fast_mover"])
                
                if stock_type == "low":
                    current_stock = random.randint(2, 12)
                    daily_sales = round(random.uniform(3.0, 8.0), 1)
                elif stock_type == "overstock":
                    current_stock = random.randint(120, 250)
                    daily_sales = round(random.uniform(0.5, 2.0), 1)
                elif stock_type == "fast_mover":
                    current_stock = random.randint(40, 80)
                    daily_sales = round(random.uniform(8.5, 16.0), 1)
                else:  # normal
                    current_stock = random.randint(25, 70)
                    daily_sales = round(random.uniform(1.5, 5.0), 1)

                supplier_name, lead_time = random.choice(SUPPLIERS)
                full_product_name = f"Zudio {item_name}"

                products.append((
                    pid, full_product_name, category, size, color, store,
                    current_stock, daily_sales, selling_price, purchase_price,
                    supplier_name, lead_time
                ))

    # Ensure we have at least 100 products
    print(f"Generated {len(products)} products.")

    cursor.executemany("""
    INSERT INTO products (
        product_id, product_name, category, size, color, store,
        current_stock, daily_sales, selling_price, purchase_price,
        supplier, lead_time_days
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, products)

    # Seed past 30 days sales history
    sales = []
    end_date = datetime.now()
    
    for prod in products:
        pid = prod[0]
        avg_daily = prod[7]
        price = prod[8]

        for days_back in range(30, 0, -1):
            sale_date = (end_date - timedelta(days=days_back)).strftime("%Y-%m-%d")
            # Fluctuate daily sales naturally around avg_daily
            qty = max(0, int(random.gauss(avg_daily, avg_daily * 0.3)))
            if qty > 0:
                total_amt = round(qty * price, 2)
                sales.append((pid, sale_date, qty, price, total_amt))

    cursor.executemany("""
    INSERT INTO sales (product_id, sale_date, quantity, selling_price, total_amount)
    VALUES (?, ?, ?, ?, ?);
    """, sales)

    conn.commit()
    conn.close()
    print(f"Seeding completed successfully with {len(products)} products and {len(sales)} sales records.")

if __name__ == "__main__":
    seed_database()
