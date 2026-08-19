from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class Product(BaseModel):
    product_id: str
    product_name: str
    category: str
    size: str
    color: str
    store: str
    current_stock: int
    daily_sales: float
    selling_price: float
    purchase_price: float
    supplier: str
    lead_time_days: int

class SaleRecord(BaseModel):
    sale_id: int
    product_id: str
    sale_date: str
    quantity: int
    selling_price: float
    total_amount: float

class CategorySales(BaseModel):
    category: str
    units_sold: int
    revenue: float

class SalesTrendPoint(BaseModel):
    date: str
    units_sold: int
    revenue: float

class DashboardSummary(BaseModel):
    total_revenue: float
    total_units_sold: int
    total_inventory_items: int
    total_inventory_value: float
    low_stock_count: int
    overstock_count: int
    fast_movers_count: int
    slow_movers_count: int
    top_selling_products: List[Dict[str, Any]]
    category_sales: List[CategorySales]
    sales_trend: List[SalesTrendPoint]

class InventoryStatusItem(BaseModel):
    product_id: str
    product_name: str
    category: str
    size: str
    color: str
    current_stock: int
    daily_sales: float
    days_until_stockout: float
    stock_status: str  # "Low Stock", "Optimal", "Overstocked"
    movement_speed: str # "Fast Moving", "Normal", "Slow Moving"

class ReorderRecommendation(BaseModel):
    product_id: str
    product_name: str
    category: str
    supplier: str
    current_stock: int
    daily_sales: float
    lead_time_days: int
    safety_stock: int
    reorder_point: int
    days_remaining: float
    recommended_reorder_qty: int
    status: str # "CRITICAL REORDER", "REORDER NEEDED", "HEALTHY"

class AgentQueryRequest(BaseModel):
    query: str

class AgentQueryResponse(BaseModel):
    query: str
    answer: str
    source: str  # "Gemini AI" or "Rule-based Engine"
    related_data: Optional[List[Dict[str, Any]]] = None
