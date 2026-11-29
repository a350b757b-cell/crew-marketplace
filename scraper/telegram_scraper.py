import os
import asyncio
import json
from datetime import datetime
from telethon import TelegramClient
from telethon.tl.types import Message, MessageMediaPhoto
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv('TELEGRAM_API_ID'))
API_HASH = os.getenv('TELEGRAM_API_HASH')
SESSION_NAME = 'crew_marketplace_session'

# Target groups - supports usernames, IDs, or invite links
# Examples: 'group_username', -1001234567890, 'https://t.me/+RY_sAgLjRHcxZGJk'
TARGET_GROUPS = [
    'https://t.me/+RY_sAgLjRHcxZGJk',  # 🇪🇹🇪🇹 CREW COMMUNICATION
    'https://t.me/+gGliwMV0IolkNGM0',   # Additional crew group
    'miresells',                         # @miresells group
    'Marketcenter1',                     # @Marketcenter1 group
    'Dailyfashionbykim',                 # @Dailyfashionbykim group
    'machesmarket',                      # @machesmarket group
    'danatoutstandingfashion',           # @danatoutstandingfashion group
    'ethio_Amazon_group',                # @ethio_Amazon_group group
    'sellnbuyanything',                  # @sellnbuyanything group
    'mekinanet',                         # @mekinanet group
    'gulitt',                            # @gulitt group
    'merkato101',                        # @merkato101 group
    -1183819296,                         # Group by ID
    'buying_selling_everything',         # @buying_selling_everything group
    'onlinemarketethio',                 # @onlinemarketethio group
    'Gojo_Fashion',                      # @Gojo_Fashion group
    'apluscomputer',                     # @apluscomputer group
    'ethioshopch',                       # @ethioshopch group
    'onlineshoppingmarket2023',          # @onlineshoppingmarket2023 group
    'Glamour_decors',                    # @Glamour_decors group
    'gogetstudios',                      # @gogetstudios group
    'macnotmarket',                      # @macnotmarket group
    'zembilshoppingcenter',              # @zembilshoppingcenter group
    'AbdiOriginalTech',                  # @AbdiOriginalTech group
    'Shoppinget',                        # @Shoppinget group
    # Add more groups here
]

class TelegramScraper:
    def __init__(self):
        self.client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
        self.data_dir = 'data/raw_messages'
        os.makedirs(self.data_dir, exist_ok=True)
    
    async def download_image(self, message, group_id):
        """Download image from message if it exists"""
        if message.media and isinstance(message.media, MessageMediaPhoto):
            try:
                # Create images directory
                img_dir = f"data/images/{group_id}"
                os.makedirs(img_dir, exist_ok=True)
                
                # Download the image
                img_path = f"{img_dir}/{message.id}.jpg"
                await message.download_media(file=img_path)
                
                return f"images/{group_id}/{message.id}.jpg"
            except Exception as e:
                print(f"Error downloading image for message {message.id}: {e}")
                return None
        return None
    
    async def scrape_group(self, group_identifier, limit=1000):
        """Scrape messages from a specific group"""
        try:
            entity = await self.client.get_entity(group_identifier)
            messages = []
            
            async for message in self.client.iter_messages(entity, limit=limit):
                if message.text or message.media:  # Text OR media messages
                    # Download image if present
                    image_path = await self.download_image(message, entity.id)
                    
                    msg_data = {
                        'id': message.id,
                        'group_id': entity.id,
                        'group_name': entity.title,
                        'sender_id': message.sender_id,
                        'text': message.text or '',
                        'date': message.date.isoformat(),
                        'has_media': message.media is not None,
                        'image_path': image_path,
                        'reply_to': message.reply_to_msg_id if message.reply_to else None
                    }
                    messages.append(msg_data)
            
            # Save raw data
            filename = f"{self.data_dir}/{entity.id}_{datetime.now().strftime('%Y%m%d')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)
            
            print(f"Scraped {len(messages)} messages from {entity.title}")
            return messages
            
        except Exception as e:
            print(f"Error scraping {group_identifier}: {e}")
            return []
    
    async def run(self):
        print("Starting Telegram client...")
        print(f"API ID: {API_ID}")
        print(f"Session: {SESSION_NAME}")
        
        await self.client.start()
        print("Scraper started...")
        
        for group in TARGET_GROUPS:
            await self.scrape_group(group, limit=500)
            await asyncio.sleep(5)  # Rate limiting
        
        await self.client.disconnect()

if __name__ == '__main__':
    scraper = TelegramScraper()
    asyncio.run(scraper.run())
