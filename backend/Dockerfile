FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    wget \
    openjdk-17-jre-headless \
    nodejs \
    npm \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install ESLint globally
RUN npm install -g eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin

# Setup Checkstyle
WORKDIR /opt/checkstyle
RUN wget -O checkstyle.jar https://github.com/checkstyle/checkstyle/releases/download/checkstyle-10.15.0/checkstyle-10.15.0-all.jar

# Setup Backend app directory
WORKDIR /app

# Copy requirements and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create directory for cloned repos
RUN mkdir -p /app/repos

EXPOSE 8000

# Script to run migrations and start backend
CMD ["sh", "-c", "alembic upgrade head || true && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
