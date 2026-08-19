import pandas as pd
import sqlite3
from data.database import get_db_connection

def get_products_df() -> pd.DataFrame:
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM products", conn)
    conn.close()
    return df

def get_sales_df() -> pd.DataFrame:
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    return df

def calculate_inventory_intelligence():
    df = get_products_df()
    if df.empty:
        return []

    # Calculate days until stockout safely
    df['days_until_stockout'] = df.apply(
        lambda row: round(row['current_stock'] / row['daily_sales'], 1) if row['daily_sales'] > 0 else 999.0,
        axis=1
    )

    # Reorder Point = Daily Sales * Lead Time
    df['reorder_point'] = df['daily_sales'] * df['lead_time_days']

    # Stock Status Classification
    def get_stock_status(row):
        if row['current_stock'] <= row['reorder_point']:
            return "Low Stock"
        elif row['current_stock'] > (row['daily_sales'] * 30):
            return "Overstocked"
        else:
            return "Optimal"

    # Movement Speed Classification
    def get_movement_speed(row):
        if row['daily_sales'] >= 6.0:
            return "Fast Moving"
        elif row['daily_sales'] <= 1.5:
            return "Slow Moving"
        else:
            return "Normal"

    df['stock_status'] = df.apply(get_stock_status, axis=1)
    df['movement_speed'] = df.apply(get_movement_speed, axis=1)

    return df.to_dict(orient="records")

def get_dashboard_summary():
    products_df = get_products_df()
    sales_df = get_sales_df()

    total_revenue = float(sales_df['total_amount'].sum()) if not sales_df.empty else 0.0
    total_units_sold = int(sales_df['quantity'].sum()) if not sales_df.empty else 0
    total_inventory_items = int(products_df['current_stock'].sum()) if not products_df.empty else 0
    total_inventory_value = float((products_df['current_stock'] * products_df['selling_price']).sum()) if not products_df.empty else 0.0

    # Stock Intelligence Counts
    products_df['reorder_point'] = products_df['daily_sales'] * products_df['lead_time_days']
    low_stock_count = int((products_df['current_stock'] <= products_df['reorder_point']).sum())
    overstock_count = int((products_df['current_stock'] > (products_df['daily_sales'] * 30)).sum())
    fast_movers_count = int((products_df['daily_sales'] >= 6.0).sum())
    slow_movers_count = int((products_df['daily_sales'] <= 1.5).sum())

    # Top Selling Products (by total quantity sold in sales history)
    if not sales_df.empty:
        top_sales = sales_df.groupby('product_id').agg(
            total_sold=('quantity', 'sum'),
            total_rev=('total_amount', 'sum')
        ).reset_index()

        merged_top = pd.merge(top_sales, products_df, on='product_id')
        top_selling = merged_top.sort_values(by='total_sold', ascending=False).head(5)[
            ['product_id', 'product_name', 'category', 'total_sold', 'total_rev', 'selling_price']
        ].to_dict(orient='records')
    else:
        top_selling = []

    # Category-wise Sales Performance
    if not sales_df.empty:
        merged_sales = pd.merge(sales_df, products_df[['product_id', 'category']], on='product_id')
        cat_df = merged_sales.groupby('category').agg(
            units_sold=('quantity', 'sum'),
            revenue=('total_amount', 'sum')
        ).reset_index().sort_values(by='revenue', ascending=False)
        category_sales = cat_df.to_dict(orient='records')
    else:
        category_sales = []

    # Sales Trend (Daily totals over time)
    if not sales_df.empty:
        trend_df = sales_df.groupby('sale_date').agg(
            units_sold=('quantity', 'sum'),
            revenue=('total_amount', 'sum')
        ).reset_index().rename(columns={'sale_date': 'date'}).sort_values(by='date')

        # Format revenue to round 2 decimal places
        trend_df['revenue'] = trend_df['revenue'].round(2)
        sales_trend = trend_df.to_dict(orient='records')
    else:
        sales_trend = []

    return {
        "total_revenue": round(total_revenue, 2),
        "total_units_sold": total_units_sold,
        "total_inventory_items": total_inventory_items,
        "total_inventory_value": round(total_inventory_value, 2),
        "low_stock_count": low_stock_count,
        "overstock_count": overstock_count,
        "fast_movers_count": fast_movers_count,
        "slow_movers_count": slow_movers_count,
        "top_selling_products": top_selling,
        "category_sales": category_sales,
        "sales_trend": sales_trend
    }
