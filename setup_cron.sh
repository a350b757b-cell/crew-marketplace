#!/bin/bash
# Setup automatic scraping every 6 hours

echo "Setting up automatic scraping..."

# Get the project directory
PROJECT_DIR="/home/cali/.openclaw/workspace/crew-marketplace"

# Add cron job (runs every 6 hours)
(crontab -l 2>/dev/null; echo "0 */6 * * * cd $PROJECT_DIR && ./run_scraper.sh >> $PROJECT_DIR/logs/scraper.log 2>&1") | crontab -

# Create logs directory
mkdir -p "$PROJECT_DIR/logs"

echo "✅ Cron job set up!"
echo "Scraper will run every 6 hours (00:00, 06:00, 12:00, 18:00)"
echo "Logs will be saved to: $PROJECT_DIR/logs/scraper.log"
echo ""
echo "To check cron jobs: crontab -l"
echo "To remove: crontab -r"
