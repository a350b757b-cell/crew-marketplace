# 🇪🇹 CrewMarketplace

Scrape Telegram buy/sell groups for Ethiopian Airlines cabin crew and build a searchable marketplace.

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  SCRAPER    │────▶│  PROCESSOR  │────▶│     API     │
│  (Python)   │     │  (Python)   │     │  (FastAPI)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                                          ┌────┴────┐
                                          │  React  │
                                          │ Frontend│
                                          └─────────┘
```

## Quick Start

### 1. Get Telegram API Credentials

1. Visit [my.telegram.org](https://my.telegram.org)
2. Log in with your Telegram account
3. Go to "API development tools"
4. Create a new app:
   - App title: `CrewMarketplace`
   - Short name: `crewmarket`
   - URL: `https://localhost`
   - Description: `Personal marketplace scraper`
5. Save your `api_id` and `api_hash`

### 2. Setup Scraper

```bash
cd scraper
cp .env.example .env
# Edit .env and add your API credentials
pip install -r requirements.txt
python telegram_scraper.py
```

**First run:** You'll need to authenticate with your phone number and Telegram code.

### 3. Process Messages

```bash
cd processor
python listing_extractor.py
```

This extracts buy/sell listings and stores them in SQLite.

### 4. Start API

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload
```

API docs available at: http://localhost:8000/docs

### 5. Start Frontend

```bash
cd frontend
npm install
npm start
```

App runs at: http://localhost:3000

## Project Structure

```
crew-marketplace/
├── scraper/              # Telegram API scraper
│   ├── telegram_scraper.py
│   ├── requirements.txt
│   └── .env.example
├── processor/            # NLP extraction & database
│   ├── listing_extractor.py
│   └── requirements.txt
├── api/                  # FastAPI backend
│   ├── main.py
│   └── requirements.txt
├── frontend/             # React web app
│   ├── src/
│   │   ├── App.js
│   │   ├── App.css
│   │   └── index.js
│   └── package.json
└── data/                 # Data storage
    ├── raw_messages/     # Scraped JSON files
    └── marketplace.db    # SQLite database
```

## Configuration

### Target Groups

Edit `scraper/telegram_scraper.py` and add your group usernames:

```python
TARGET_GROUPS = [
    'ethiopian_crew_market',  # Replace with actual group usernames
    'cabin_crew_buysell',
    # Add more groups here
]
```

### Environment Variables

Create `scraper/.env`:

```
TELEGRAM_API_ID=your_api_id_here
TELEGRAM_API_HASH=your_api_hash_here
TARGET_GROUPS=group1,group2
MESSAGE_LIMIT=1000
RATE_LIMIT_DELAY=5
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | API info |
| `GET /listings` | Get all listings (with filters) |
| `GET /listings/{id}` | Get specific listing |
| `GET /categories` | Get all categories |
| `GET /stats` | Get marketplace statistics |

### Filter Parameters

- `category` - Filter by category
- `listing_type` - `sell` or `buy`
- `search` - Text search in title/description
- `min_price` / `max_price` - Price range
- `limit` / `offset` - Pagination

## Security Notes

⚠️ **Important:**
- Never commit `.env` files or session files to Git
- Your `api_id` and `api_hash` are tied to your Telegram account
- Don't expose other users' data publicly
- Respect Telegram's rate limits

## Next Steps

- [ ] Add user authentication
- [ ] Improve NLP with spaCy/NLTK
- [ ] Add image support for listings
- [ ] Deploy to VPS/cloud
- [ ] Add admin dashboard
- [ ] Implement search with Elasticsearch

## License

Private project for educational purposes.
