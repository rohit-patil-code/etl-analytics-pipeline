FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables to optimize Python execution inside containers
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system dependencies if required for database client drivers
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source code
COPY . .

# Expose API port
EXPOSE 5000

# Default execution starts the Flask backend API server
CMD ["python", "-m", "api.app"]
