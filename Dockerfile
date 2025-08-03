# Use official Python slim image
FROM python:3.10-slim

# Install dependencies
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose MCP server port
EXPOSE 8000

# Default command: start FastAPI MCP server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
