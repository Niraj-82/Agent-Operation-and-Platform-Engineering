#!/bin/bash

echo "🚀 Starting Procurement AI Agent Deployment..."

# 1. Check for .env file
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your GEMINI_API_KEY before running."
    exit 1
fi

# 2. Run the terminal demo
echo "✅ Configuration found! Running the terminal demonstration..."
echo "--------------------------------------------------------"
docker compose run --rm agent python demo.py

# Optional: Clean up containers after demo finishes
# docker compose down
