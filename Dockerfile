FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY api/requirements.txt .
COPY scraper/requirements.txt scraper-requirements.txt
RUN pip install --no-cache-dir -r requirements.txt -r scraper-requirements.txt

# Copy application code
COPY api/ ./api/
COPY processor/ ./processor/
COPY scraper/ ./scraper/

# Create data directory
RUN mkdir -p data/raw_messages

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
