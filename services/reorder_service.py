import pandas as pd
from services.inventory_service import get_products_df

def get_reorder_recommendations(only_needed: bool = False):
    df = get_products_df()
    if df.empty:
        return []

    recommendations = []
    for _, row in df.iterrows():
        daily_sales = float(row['daily_sales'])
        current_stock = int(row['current_stock'])
        lead_time = int(row['lead_time_days'])

        # Calculate metrics
        lead_time_demand = daily_sales * lead_time
        safety_stock = int(round(lead_time_demand * 0.5))
        reorder_point = int(round(lead_time_demand + safety_stock))
        
        days_remaining = round(current_stock / daily_sales, 1) if daily_sales > 0 else 999.0
        
        # Target stock = 14 days future supply + lead time supply + safety stock
        target_stock = int(round((daily_sales * (lead_time + 14)) + safety_stock))
        
        if current_stock <= reorder_point:
            recommended_reorder_qty = max(10, target_stock - current_stock)
        else:
            recommended_reorder_qty = 0

        # Status determination
        if current_stock <= lead_time_demand:
            status = "CRITICAL REORDER"
        elif current_stock <= reorder_point:
            status = "REORDER NEEDED"
        else:
            status = "HEALTHY"

        rec = {
            "product_id": str(row['product_id']),
            "product_name": str(row['product_name']),
            "category": str(row['category']),
            "supplier": str(row['supplier']),
            "current_stock": current_stock,
            "daily_sales": daily_sales,
            "lead_time_days": lead_time,
            "safety_stock": safety_stock,
            "reorder_point": reorder_point,
            "days_remaining": days_remaining,
            "recommended_reorder_qty": recommended_reorder_qty,
            "status": status
        }

        if not only_needed or recommended_reorder_qty > 0:
            recommendations.append(rec)

    # Sort critical / highest reorder urgency first
    recommendations.sort(key=lambda x: (x['days_remaining'], -x['recommended_reorder_qty']))
    return recommendations
