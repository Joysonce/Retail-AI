import os
import json
from typing import Dict, Any, List
from services.inventory_service import get_dashboard_summary, get_products_df, calculate_inventory_intelligence
from services.reorder_service import get_reorder_recommendations

# --- TOOL FUNCTIONS DEFINED FOR GEMINI FUNCTION CALLING ---

def get_store_dashboard_summary() -> Dict[str, Any]:
    """Retrieves high-level store KPIs including total revenue, total units sold, inventory valuation, low stock count, overstock count, fast movers, and slow movers count."""
    return get_dashboard_summary()

def get_reorder_recommendations_tool() -> List[Dict[str, Any]]:
    """Retrieves products that need reordering, including current stock, average daily sales, lead time, safety stock, reorder point, days remaining, and recommended reorder quantity."""
    return get_reorder_recommendations(only_needed=True)

def get_inventory_status_tool() -> List[Dict[str, Any]]:
    """Retrieves full inventory intelligence metrics for all products including days until stockout, stock status (Low Stock, Optimal, Overstocked), and movement speed (Fast Moving, Normal, Slow Moving)."""
    return calculate_inventory_intelligence()

def get_category_sales_performance_tool() -> List[Dict[str, Any]]:
    """Retrieves category-wise sales revenue and total units sold performance breakdown."""
    summary = get_dashboard_summary()
    return summary.get('category_sales', [])


# Tool dispatcher dictionary
TOOL_REGISTRY = {
    "get_store_dashboard_summary": get_store_dashboard_summary,
    "get_reorder_recommendations_tool": get_reorder_recommendations_tool,
    "get_inventory_status_tool": get_inventory_status_tool,
    "get_category_sales_performance_tool": get_category_sales_performance_tool,
}

def process_agent_query(query: str) -> Dict[str, Any]:
    # Try Gemini API with Tool/Function Calling if API Key is set
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        try:
            from google import genai
            from google.genai import types
            
            client = genai.Client(api_key=api_key)
            tools_list = [
                get_store_dashboard_summary,
                get_reorder_recommendations_tool,
                get_inventory_status_tool,
                get_category_sales_performance_tool
            ]

            system_instruction = """You are the AI Store Manager Assistant for a Zudio-inspired fashion retail store.
You have access to real-time database tools. Use tools to fetch precise store metrics when answering user queries.
Format responses cleanly with clear headings, bullet points, and currency in ₹.
Be concise, action-oriented, and focus on store management decisions."""

            # Step 1: Send user query to Gemini with tools enabled
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=query,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=tools_list,
                    temperature=0.2
                )
            )

            # Step 2: Handle function calling loop
            if response.function_calls:
                function_responses = []
                for call in response.function_calls:
                    fn_name = call.name
                    if fn_name in TOOL_REGISTRY:
                        tool_result = TOOL_REGISTRY[fn_name]()
                        function_responses.append(
                            types.Part.from_function_response(
                                name=fn_name,
                                response={"result": tool_result}
                            )
                        )

                # Step 3: Send function execution results back to Gemini for final response synthesis
                final_response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[
                        types.Content(role='user', parts=[types.Part.from_text(query)]),
                        response.candidates[0].content,
                        types.Content(role='user', parts=function_responses)
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.2
                    )
                )

                if final_response.text:
                    return {
                        "query": query,
                        "answer": final_response.text.strip(),
                        "source": "Gemini AI (Tool-Using Agent)",
                        "related_data": None
                    }
            elif response.text:
                return {
                    "query": query,
                    "answer": response.text.strip(),
                    "source": "Gemini AI (Live)",
                    "related_data": None
                }

        except Exception as e:
            # Fall through to rule engine on exception
            pass

    # Gather live context for Rule-Based AI Engine Fallback
    summary = get_dashboard_summary()
    reorder_list = get_reorder_recommendations(only_needed=True)
    inventory_items = calculate_inventory_intelligence()
    return rule_based_ai_agent(query, summary, reorder_list, inventory_items)


def rule_based_ai_agent(query: str, summary: Dict[str, Any], reorder_list: List[Dict[str, Any]], inventory_items: List[Dict[str, Any]]) -> Dict[str, Any]:
    q = query.lower()

    # Intent 1: Reorder recommendations
    if any(k in q for k in ["reorder", "buy", "purchase", "order today", "restock"]):
        if not reorder_list:
            answer = "Great news! All products are currently at healthy stock levels. No immediate reorders required today."
            data = []
        else:
            top_reorders = reorder_list[:5]
            lines = [f"**Reorder Recommendations ({len(reorder_list)} items total need restock):**\n"]
            for item in top_reorders:
                lines.append(
                    f"• **{item['product_name']}** ({item['category']} - {item['supplier']}): "
                    f"Current Stock: **{item['current_stock']}** | Daily Sales: **{item['daily_sales']}** | "
                    f"Est. Days Left: **{item['days_remaining']} days** | Recommended Reorder Qty: **{item['recommended_reorder_qty']} units**"
                )
            lines.append("\n*Action Tip: Prioritize items with CRITICAL status to prevent store stockouts.*")
            answer = "\n".join(lines)
            data = top_reorders

    # Intent 2: Fast sellers / top products
    elif any(k in q for k in ["fastest", "fast moving", "top selling", "best seller", "hot selling"]):
        top_fast = [item for item in inventory_items if item['movement_speed'] == 'Fast Moving']
        top_fast.sort(key=lambda x: x['daily_sales'], reverse=True)
        top_5 = top_fast[:5]
        
        lines = ["**Fastest-Selling Products (High Demand):**\n"]
        for item in top_5:
            lines.append(
                f"• **{item['product_name']}** ({item['category']}, {item['color']}/{item['size']}): "
                f"**{item['daily_sales']} units/day** | Current Stock: **{item['current_stock']} units** (Price: ₹{item['selling_price']})"
            )
        lines.append("\n*Insight: Maintain higher safety stock for these high-velocity items to maximize sales velocity.*")
        answer = "\n".join(lines)
        data = top_5

    # Intent 3: Low stock products
    elif any(k in q for k in ["low stock", "low in stock", "running out", "stockout", "shortage", "depleting", "attention"]):
        low_items = [item for item in inventory_items if item['stock_status'] == 'Low Stock']
        low_items.sort(key=lambda x: x['days_until_stockout'])
        top_5 = low_items[:5]
        
        lines = [f"⚠️ **Low Stock Alert ({summary['low_stock_count']} products currently below reorder threshold):**\n"]
        for item in top_5:
            lines.append(
                f"• **{item['product_name']}** ({item['category']}): "
                f"Stock: **{item['current_stock']} units** | Daily Sales: **{item['daily_sales']}** | Stockout in: **{item['days_until_stockout']} days**"
            )
        lines.append("\n*Action Tip: Issue purchase orders to suppliers for these items immediately.*")
        answer = "\n".join(lines)
        data = top_5

    # Intent 4: Highest revenue category
    elif any(k in q for k in ["category", "highest revenue", "top category", "best category", "most sales"]):
        categories = summary.get('category_sales', [])
        if categories:
            top_cat = categories[0]
            lines = [
                f"🏆 **Highest Revenue Category: {top_cat['category']}**",
                f"• **Total Revenue Generated:** ₹{top_cat['revenue']:,.2f}",
                f"• **Total Units Sold:** {top_cat['units_sold']:,} units\n",
                "**Category Performance Breakdown:**"
            ]
            for cat in categories:
                lines.append(f"• **{cat['category']}**: ₹{cat['revenue']:,.2f} ({cat['units_sold']:,} units)")
            answer = "\n".join(lines)
            data = categories
        else:
            answer = "No sales history recorded yet to evaluate category performance."
            data = []

    # Intent 5: Overstocked products
    elif any(k in q for k in ["overstock", "overstocked", "excess", "too much", "surplus"]):
        over_items = [item for item in inventory_items if item['stock_status'] == 'Overstocked']
        over_items.sort(key=lambda x: x['current_stock'], reverse=True)
        top_5 = over_items[:5]
        
        lines = [f"📦 **Overstocked Inventory Alert ({summary['overstock_count']} products with >30 days supply):**\n"]
        for item in top_5:
            days_supply = round(item['current_stock'] / item['daily_sales'], 1) if item['daily_sales'] > 0 else 999
            lines.append(
                f"• **{item['product_name']}** ({item['category']}): "
                f"Current Stock: **{item['current_stock']} units** | Daily Sales: **{item['daily_sales']}** | **{days_supply} days of supply**"
            )
        lines.append("\n*Recommendation: Consider end-of-season discounts or targeted promotions for overstocked SKUs to free up working capital.*")
        answer = "\n".join(lines)
        data = top_5

    # Intent 6: Daily summary / default report
    else:
        answer = f"""📊 **Zudio Retail Store Daily Inventory & Sales Summary**

• **Total Revenue:** ₹{summary['total_revenue']:,.2f}
• **Total Units Sold:** {summary['total_units_sold']:,} items
• **Active Inventory:** {summary['total_inventory_items']:,} units (Valued at ₹{summary['total_inventory_value']:,.2f})
• **Stock Health Status:**
  - ⚠️ **Low Stock Items:** {summary['low_stock_count']} SKUs (Needs urgent reorder)
  - 📦 **Overstocked Items:** {summary['overstock_count']} SKUs (>30 days supply)
  - 🚀 **Fast-Moving Products:** {summary['fast_movers_count']} SKUs
  - 🐢 **Slow-Moving Products:** {summary['slow_movers_count']} SKUs

*Tip: You can ask me specific questions like "What should I reorder today?", "Which products are selling fastest?", or "Which category generated the highest revenue?".*"""
        data = [summary]

    return {
        "query": query,
        "answer": answer,
        "source": "Zudio Intelligence Rule Engine",
        "related_data": data
    }
