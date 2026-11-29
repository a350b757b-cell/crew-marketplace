import json
import os
import re
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional

class ListingExtractor:
    def __init__(self, db_path='../data/marketplace.db'):
        self.db_path = db_path
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
        
        # Keywords for classification - tuned for Ethiopian crew marketplace
        self.sell_keywords = ['sell', 'selling', 'for sale', 'price', 'birr', 'etb', 'ብር', 'negotiable', 'fixed price', 'duty free', 'contact me', 'available', 'buy and sell']
        self.buy_keywords = ['buy', 'buying', 'looking for', 'wanted', 'need', 'searching', 'lf', 'wtb', 'anyone from', 'space available', 'contact me']
        self.categories = {
            'electronics': ['phone', 'laptop', 'camera', 'iphone', 'samsung', 'headphone', 'ipad', 'tablet', 'charger'],
            'fashion': ['dress', 'shoes', 'bag', 'watch', 'jewelry', 'clothes', 'jacket', 'suit', 'uniform'],
            'travel': ['luggage', 'suitcase', 'bag', 'travel', 'crew', 'cabin', 'flight', 'addis', 'toronto', 'dc', 'space available'],
            'beauty': ['perfume', 'cosmetic', 'makeup', 'skincare', 'cream', 'lotion'],
            'home': ['furniture', 'kitchen', 'appliance', 'decor', 'bed', 'sofa', 'fridge'],
            'automotive': ['car', 'tire', 'battery', 'oil', 'vehicle', 'motor'],
            'alcohol': ['label', 'whiskey', 'vodka', 'tequila', 'wine', 'beer', 'gin', 'champagne'],
            'services': ['sex', 'video', 'photo', 'chat']
        }
    
    def init_database(self):
        """Create SQLite database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id BIGINT UNIQUE,
                group_id BIGINT,
                group_name TEXT,
                sender_id BIGINT,
                raw_text TEXT,
                listing_type TEXT,  -- 'sell', 'buy', 'unknown'
                category TEXT,
                title TEXT,
                description TEXT,
                price TEXT,
                currency TEXT,
                contact_info TEXT,
                image_path TEXT,
                date_posted TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_listing_type ON listings(listing_type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON listings(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON listings(date_posted)')
        
        conn.commit()
        conn.close()
    
    def classify_intent(self, text: str) -> str:
        """Classify if message is buy or sell"""
        text_lower = text.lower()
        
        sell_score = sum(1 for kw in self.sell_keywords if kw in text_lower)
        buy_score = sum(1 for kw in self.buy_keywords if kw in text_lower)
        
        if sell_score > buy_score:
            return 'sell'
        elif buy_score > sell_score:
            return 'buy'
        return 'unknown'
    
    def extract_price(self, text: str) -> tuple:
        """Extract price and currency from text"""
        # Match patterns like: 5000 birr, 5000 ETB, 5000birr, etc.
        price_patterns = [
            r'(\d{3,6})\s*(birr|etb|ብር)',
            r'(\d{3,6})\s*(negotiable|fixed)',
            r'price[:\s]*(\d{3,6})',
            r'(\d{3,6})\s*etb',
        ]
        
        for pattern in price_patterns:
            match = re.search(pattern, text.lower())
            if match:
                price = match.group(1)
                currency = match.group(2) if len(match.groups()) > 1 else 'ETB'
                return price, currency.upper()
        
        return None, None
    
    def extract_category(self, text: str) -> str:
        """Categorize the listing"""
        text_lower = text.lower()
        
        category_scores = {}
        for category, keywords in self.categories.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            return max(category_scores, key=category_scores.get)
        return 'miscellaneous'
    
    def extract_contact(self, text: str) -> Optional[str]:
        """Extract phone numbers or Telegram handles"""
        # Phone patterns (Ethiopian)
        phone_pattern = r'(\+251\s?\d{9}|09\d{8}|07\d{8})'
        phone_match = re.search(phone_pattern, text)
        
        # Telegram handle
        tg_pattern = r'@(\w{3,32})'
        tg_match = re.search(tg_pattern, text)
        
        contacts = []
        if phone_match:
            contacts.append(f"Phone: {phone_match.group(1)}")
        if tg_match:
            contacts.append(f"Telegram: @{tg_match.group(1)}")
        
        return ', '.join(contacts) if contacts else None
    
    def process_message(self, msg: Dict) -> Optional[Dict]:
        """Process a single message into structured listing"""
        text = msg.get('text', '')
        if not text or len(text) < 20:  # Skip very short messages
            return None
        
        listing_type = self.classify_intent(text)
        if listing_type == 'unknown':
            return None  # Skip non-listing messages
        
        price, currency = self.extract_price(text)
        category = self.extract_category(text)
        contact = self.extract_contact(text)
        
        # Generate title from first line or first 50 chars
        title = text.split('\n')[0][:50]
        
        return {
            'message_id': msg['id'],
            'group_id': msg['group_id'],
            'group_name': msg['group_name'],
            'sender_id': msg['sender_id'],
            'raw_text': text,
            'listing_type': listing_type,
            'category': category,
            'title': title,
            'description': text[:500],  # First 500 chars
            'price': price,
            'currency': currency,
            'contact_info': contact,
            'image_path': msg.get('image_path'),
            'date_posted': msg['date']
        }
    
    def save_listing(self, listing: Dict):
        """Save listing to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO listings 
                (message_id, group_id, group_name, sender_id, raw_text, 
                 listing_type, category, title, description, price, currency,
                 contact_info, image_path, date_posted)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                listing['message_id'], listing['group_id'], listing['group_name'],
                listing['sender_id'], listing['raw_text'], listing['listing_type'],
                listing['category'], listing['title'], listing['description'],
                listing['price'], listing['currency'], listing['contact_info'],
                listing.get('image_path'), listing['date_posted']
            ))
            conn.commit()
        except Exception as e:
            print(f"Error saving listing: {e}")
        finally:
            conn.close()
    
    def process_file(self, filepath: str):
        """Process a raw messages JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            messages = json.load(f)
        
        listings_count = 0
        for msg in messages:
            listing = self.process_message(msg)
            if listing:
                self.save_listing(listing)
                listings_count += 1
        
        print(f"Processed {len(messages)} messages, extracted {listings_count} listings")
        return listings_count
    
    def get_stats(self):
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM listings")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT listing_type, COUNT(*) FROM listings GROUP BY listing_type")
        types = {row[0]: row[1] for row in cursor.fetchall()}
        
        cursor.execute("SELECT category, COUNT(*) FROM listings GROUP BY category")
        categories = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            'total_listings': total,
            'by_type': types,
            'by_category': categories
        }

if __name__ == '__main__':
    extractor = ListingExtractor()
    
    # Process all raw files
    import glob
    for file in glob.glob('../scraper/data/raw_messages/*.json'):
        print(f"Processing {file}...")
        extractor.process_file(file)
    
    # Print stats
    stats = extractor.get_stats()
    print("\n=== Database Statistics ===")
    print(f"Total listings: {stats['total_listings']}")
    print(f"By type: {stats['by_type']}")
    print(f"By category: {stats['by_category']}")
