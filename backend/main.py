import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from data.database import DB_PATH, get_db_connection
from data.seed_data import seed_database
from backend.routes import router

app = FastAPI(
    title="AI Retail Inventory & Sales Assistant",
    description="Zudio-inspired Fashion Retail Analytics & AI Reorder System",
    version="1.0.0"
)

# CORS middleware for local frontend flexibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure database exists & is seeded on startup
@app.on_event("startup")
def startup_event():
    if not DB_PATH.exists():
        print("Database not found. Seeding new dataset...")
        seed_database()
    else:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM products;")
        count = cursor.fetchone()[0]
        conn.close()
        if count == 0:
            print("Database empty. Seeding dataset...")
            seed_database()

# Include API router with /api prefix as well as root-level aliases
app.include_router(router, prefix="/api", tags=["API"])
app.include_router(router, tags=["API-Direct"])

# Mount static frontend
frontend_dir = Path(__file__).parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")
