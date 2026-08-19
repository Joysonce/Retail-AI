from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional, Dict, Any
from models.schemas import (
    Product, DashboardSummary, InventoryStatusItem,
    ReorderRecommendation, AgentQueryRequest, AgentQueryResponse
)
from services.inventory_service import (
    get_products_df, get_sales_df, calculate_inventory_intelligence, get_dashboard_summary
)
from services.reorder_service import get_reorder_recommendations
from services.ai_agent_service import process_agent_query

router = APIRouter()

@router.get("/products", response_model=List[Dict[str, Any]])
def get_products(category: Optional[str] = None, search: Optional[str] = None):
    df = get_products_df()
    if df.empty:
        return []
    
    if category and category != "All":
        df = df[df['category'] == category]
        
    if search:
        search_lower = search.lower()
        df = df[
            df['product_name'].str.lower().str.contains(search_lower) |
            df['product_id'].str.lower().str.contains(search_lower) |
            df['color'].str.lower().str.contains(search_lower)
        ]
        
    return df.to_dict(orient="records")

@router.get("/sales")
def get_sales(limit: int = 100):
    df = get_sales_df()
    if df.empty:
        return []
    df = df.sort_values(by="sale_date", ascending=False).head(limit)
    return df.to_dict(orient="records")

@router.get("/inventory", response_model=List[Dict[str, Any]])
def get_inventory():
    return calculate_inventory_intelligence()

@router.get("/dashboard", response_model=DashboardSummary)
def get_dashboard():
    return get_dashboard_summary()

@router.get("/recommendations", response_model=List[Dict[str, Any]])
def get_recommendations(only_needed: bool = False):
    return get_reorder_recommendations(only_needed=only_needed)

@router.post("/agent", response_model=AgentQueryResponse)
def query_agent(body: AgentQueryRequest):
    if not body.query or not body.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    return process_agent_query(body.query.strip())

@router.get("/agent", response_model=AgentQueryResponse)
def query_agent_get(q: str = Query(..., description="The query string")):
    if not q or not q.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    return process_agent_query(q.strip())
