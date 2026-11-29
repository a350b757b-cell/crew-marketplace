#!/bin/bash
# CrewMarketplace Auto-Scraper
# Run this to scrape, process, and update everything automatically

set -e

echo "🚀 Starting CrewMarketplace Auto-Scraper..."

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Step 1: Scrape Telegram groups
echo "📱 Scraping Telegram groups..."
cd scraper
python telegram_scraper.py
cd ..

# Step 2: Process messages into listings
echo "🧠 Processing messages..."
cd processor
python listing_extractor.py
cd ..

# Step 3: Show stats
echo ""
echo "✅ Done! Here's what we have:"
python3 -c "
import sqlite3
conn = sqlite3.connect('data/marketplace.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM listings')
total = cursor.fetchone()[0]
cursor.execute('SELECT listing_type, COUNT(*) FROM listings GROUP BY listing_type')
types = dict(cursor.fetchall())
cursor.execute('SELECT category, COUNT(*) FROM listings GROUP BY category ORDER BY COUNT(*) DESC')
cats = cursor.fetchall()
conn.close()
print(f'Total listings: {total}')
print(f'By type: {types}')
print('By category:')
for cat, count in cats:
    print(f'  {cat}: {count}')
"

echo ""
echo "🎉 All done! Start the API with: uvicorn api.main:app --reload"
