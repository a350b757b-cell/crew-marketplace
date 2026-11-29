from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import os
import sqlite3
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="CrewMarketplace API", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Listing(BaseModel):
    id: int
    title: str
    description: str
    listing_type: str
    category: str
    price: Optional[str]
    currency: Optional[str]
    contact_info: Optional[str]
    date_posted: str
    group_name: str

class Stats(BaseModel):
    total_listings: int
    by_type: dict
    by_category: dict

def get_db():
    # Database is created by processor, which stores it in ../data/
    db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'marketplace.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
def root():
    return {
        "message": "CrewMarketplace API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/listings", response_model=List[Listing])
def get_listings(
    category: Optional[str] = None,
    listing_type: Optional[str] = None,
    search: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    limit: int = Query(50, le=100),
    offset: int = 0
):
    conn = get_db()
    cursor = conn.cursor()
    
    query = "SELECT * FROM listings WHERE is_active = 1"
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if listing_type:
        query += " AND listing_type = ?"
        params.append(listing_type)
    
    if search:
        query += " AND (title LIKE ? OR description LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    
    if min_price:
        query += " AND CAST(price AS INTEGER) >= ?"
        params.append(min_price)
    
    if max_price:
        query += " AND CAST(price AS INTEGER) <= ?"
        params.append(max_price)
    
    query += " ORDER BY date_posted DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

@app.get("/categories")
def get_categories():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT category FROM listings WHERE is_active = 1 ORDER BY category")
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return {"categories": categories}

@app.get("/stats", response_model=Stats)
def get_stats():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM listings")
    total = cursor.fetchone()[0]
    
    cursor.execute("SELECT listing_type, COUNT(*) FROM listings GROUP BY listing_type")
    types = {row[0]: row[1] for row in cursor.fetchall()}
    
    cursor.execute("SELECT category, COUNT(*) FROM listings GROUP BY category")
    categories = {row[0]: row[1] for row in cursor.fetchall()}
    
    conn.close()
    
    return {
        "total_listings": total,
        "by_type": types,
        "by_category": categories
    }

@app.get("/listings/{listing_id}")
def get_listing(listing_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM listings WHERE id = ?", (listing_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return {"error": "Listing not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
