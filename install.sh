#!/bin/bash

echo "🚀 Starting Procurement AI Agent Deployment..."

# 1. Start the Ollama container in the background
echo "📦 Starting Ollama service..."
docker compose up -d ollama

# Wait a few seconds for the Ollama API to initialize
sleep 5

# 2. Pull the Qwen model inside the Ollama container
echo "🧠 Downloading Qwen 2.5 (1.5B) model (this may take a minute)..."
docker exec ollama ollama pull qwen2.5:1.5b

# 3. Run the terminal demo
echo "✅ Setup complete! Running the terminal demonstration..."
echo "--------------------------------------------------------"
docker compose run --rm agent python demo.py

# Optional: Clean up containers after demo finishes
# docker compose down
