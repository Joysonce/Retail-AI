import os
from google import genai
from google.genai import types

def get_store_summary() -> dict:
    """Get the overall store revenue, total units sold, inventory valuation, and stock health counts."""
    return {
        "total_revenue": 13952425.0,
        "total_units_sold": 21075,
        "low_stock_count": 58,
        "overstock_count": 33
    }

def get_reorder_list() -> list:
    """Get list of products that need reordering along with recommended reorder quantities."""
    return [
        {"product_name": "Zudio Pack of 3 Ankle Socks", "recommended_reorder_qty": 167, "current_stock": 12}
    ]

api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if api_key:
    client = genai.Client(api_key=api_key)
    # Test function calling
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents="What should I reorder today?",
        config=types.GenerateContentConfig(
            tools=[get_store_summary, get_reorder_list],
            temperature=0.1
        )
    )
    print("Function calls made:", response.function_calls)
    print("Text:", response.text)
else:
    print("No API key provided, testing offline definition.")
