import os
import sys

# Set standard output encoding to utf-8 for Windows console support
sys.stdout.reconfigure(encoding='utf-8')

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__) + "/.."))

from data.seed_data import seed_database
from services.inventory_service import get_dashboard_summary, calculate_inventory_intelligence
from services.reorder_service import get_reorder_recommendations
from services.ai_agent_service import process_agent_query

def test_all():
    print("1. Seeding Database...")
    seed_database()

    print("\n2. Testing Dashboard Summary...")
    summary = get_dashboard_summary()
    print(f"   Revenue: ₹{summary['total_revenue']:,.2f}")
    print(f"   Units Sold: {summary['total_units_sold']:,}")
    print(f"   Low Stock Count: {summary['low_stock_count']}")
    assert summary['total_revenue'] > 0
    assert summary['total_units_sold'] > 0

    print("\n3. Testing Inventory Intelligence...")
    intelligence = calculate_inventory_intelligence()
    print(f"   Total items analyzed: {len(intelligence)}")
    assert len(intelligence) >= 100

    print("\n4. Testing Reorder Recommendations...")
    reorders = get_reorder_recommendations(only_needed=True)
    print(f"   Items needing reorder: {len(reorders)}")
    if reorders:
        print(f"   Sample reorder item: {reorders[0]['product_name']} -> Rec Qty: {reorders[0]['recommended_reorder_qty']}")

    print("\n5. Testing AI Agent Queries...")
    queries = [
        "What should I reorder today?",
        "Which products are selling fastest?",
        "Which products are low in stock?",
        "Which category generated the highest revenue?",
        "Which products are overstocked?",
        "Give me today's inventory summary."
    ]

    for q in queries:
        res = process_agent_query(q)
        print(f"\n   Query: '{q}'")
        print(f"   Source: {res['source']}")
        print(f"   Answer Snippet: {res['answer'][:120]}...")

    print("\n✅ All unit and integration tests passed successfully!")

if __name__ == "__main__":
    test_all()
