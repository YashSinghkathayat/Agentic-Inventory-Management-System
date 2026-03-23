# Use an official Python runtime as a production image base
FROM python:3.10-slim

# Set environment variables for safer Python execution
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies before copying the complete codebase for better caching
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose both backend (8000) and frontend (8501) ports
EXPOSE 8000 8501
