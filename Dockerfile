FROM python:3.12-slim

WORKDIR /app

# Copy dependencies and install them
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the actual Python code
COPY backend/ .

# Default command (can be overridden)
CMD ["python", "demo.py"]
