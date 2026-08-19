# AI Retail Inventory & Sales Assistant (Zudio-Inspired)

An end-to-end MVP web application built for fashion store managers to analyze sales velocity, detect stockout risks, automate inventory reorders, and converse with an **AI Retail Manager Assistant**. Inspired by Zudio's high-turnover fast-fashion model.

![Zudio AI Dashboard](https://img.shields.io/badge/Stack-Python%20%7C%20FastAPI%20%7C%20SQLite%20%7C%20Pandas%20%7C%20Gemini%20AI-blueviolet)

---

## 🌟 Key Features

1. **Realistic Zudio Fashion Dataset**
   - 100+ sample products across 7 fashion categories: *Men's T-Shirts, Women's Kurtis, Jeans, Dresses, Kids Wear, Footwear, Accessories*.
   - Attributes: Product ID, Category, Size, Color, Store, Stock level, Daily sales, Selling & Purchase prices, Supplier, Lead time.
   - 30-day historical transaction logs for sales trend analysis.

2. **Real-Time Analytics Dashboard**
   - Total Revenue, Units Sold, Current Inventory Count & Valuation, Low Stock Alerts.
   - Interactive Chart.js visualizers: 30-Day Sales Trend, Category Revenue Distribution, Stock Health Status.

3. **Inventory Intelligence Engine**
   - Automated classification: **Low Stock** ($Stock \le ROP$), **Overstocked** ($Stock > 30\text{ days}$), **Fast-Moving** ($\ge 6\text{ units/day}$), and **Slow-Moving** ($\le 1.5\text{ units/day}$).
   - **Days until Stockout** calculation ($Current Stock / Daily Sales$).

4. **Automated Reorder Recommendation System**
   - Reorder Point formula: $ROP = (\text{Daily Sales} \times \text{Lead Time}) + \text{Safety Stock}$.
   - Recommended Reorder Qty calculation based on target horizon demand.

5. **Hybrid AI Manager Assistant**
   - Natural language Q&A interface for store managers.
   - Powered by **Google Gemini AI** when `GEMINI_API_KEY` is provided.
   - Smart **Rule-Based Retail Intelligence Engine** fallback if API key is absent, guaranteeing 100% offline demo functionality.

---

## 🏗️ Project Structure

```
RetailAI/
├── backend/
│   ├── main.py              # FastAPI app configuration & static file mounting
│   └── routes.py            # REST API routes (/products, /sales, /inventory, /dashboard, /recommendations, /agent)
├── data/
│   ├── database.py          # SQLite connection and database schema manager
│   ├── seed_data.py         # Seed generator (100+ SKUs & 30-day sales history)
│   └── retail.db            # SQLite database (auto-generated)
├── models/
│   └── schemas.py           # Pydantic schemas for API request/response validation
├── services/
│   ├── inventory_service.py # Pandas metrics & dashboard summary calculation
│   ├── reorder_service.py   # Reorder point & recommended quantity engine
│   └── ai_agent_service.py  # Gemini AI Agent + Rule-based fallback engine
├── frontend/
│   ├── index.html           # Dark modern dashboard layout
│   ├── style.css            # Zudio fashion aesthetics (glassmorphism, vibrant colors)
│   └── app.js               # Dynamic charts, API fetching & AI chat logic
├── requirements.txt         # Python dependencies
├── run.py                   # One-command server launcher
└── README.md                # Documentation & API reference
```

---

## ⚡ Quick Start & Setup

### Prerequisites
- Python 3.9+ installed on your system.

### 1. Clone & Install Dependencies

```bash
# Navigate to project directory
cd RetailAI

# Install required Python packages
pip install -r requirements.txt
```

### 2. (Optional) Configure Gemini API Key

If you wish to enable full LLM generative capabilities:
```bash
# Windows PowerShell:
$env:GEMINI_API_KEY="your_actual_gemini_api_key"

# Linux/macOS:
export GEMINI_API_KEY="your_actual_gemini_api_key"
```
*Note: If no key is set, the system automatically uses the internal rule-based engine.*

### 3. Run the Application

```bash
python run.py
```

Open your browser and visit: **`http://127.0.0.1:8000`**

---

## 📡 API Endpoints Summary

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/dashboard` | `GET` | Overall KPIs, revenue, units sold, top products & sales trend |
| `/api/products` | `GET` | List all SKUs with optional `category` or `search` query filters |
| `/api/inventory` | `GET` | Calculated inventory intelligence (stockout days, stock status, speed) |
| `/api/sales` | `GET` | Recent sales transaction logs |
| `/api/recommendations` | `GET` | Reorder recommendations ($ROP$, safety stock, recommended qty) |
| `/api/agent` | `POST`/`GET` | Query AI assistant ("What should I reorder today?") |

---

## 📊 Sample AI Queries to Try

- *"What should I reorder today?"*
- *"Which products are selling fastest?"*
- *"Which products are low in stock?"*
- *"Which category generated the highest revenue?"*
- *"Which products are overstocked?"*
- *"Give me today's inventory summary."*

---
*Disclaimer: This is a portfolio/demo project showcasing retail AI and data analytics. Not affiliated with Tata Zudio.*
