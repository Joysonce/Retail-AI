import sys
import uvicorn
from pathlib import Path
from data.database import DB_PATH
from data.seed_data import seed_database

def main():
    print("==================================================")
    print("🚀 ZUDIO AI - Retail Inventory & Sales Assistant")
    print("==================================================")
    
    # Auto-seed database if missing
    if not DB_PATH.exists():
        print("📁 Initializing database and generating 100+ sample products...")
        seed_database()
        print("✅ Database ready.")

    print("\n🌐 Starting FastAPI Web Server & UI Dashboard...")
    print("📍 URL: http://127.0.0.1:8000")
    print("==================================================\n")

    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    main()
