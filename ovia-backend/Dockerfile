
# ============================================
# OVIA BACKEND - Dockerfile
# ============================================

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies required by OpenCV
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy Python requirements first
# This improves Docker build caching
COPY ovia-backend/requirements.txt ./requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY ovia-backend/ ./ovia-backend/

# Copy ML resources
COPY ovia-ML/ ./ovia-ML/

# Set backend working directory
WORKDIR /app/ovia-backend

# Create persistent data and upload directories
RUN mkdir -p /app/data static/uploads

# Environment configuration
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV DATABASE_URL=sqlite:////app/data/ovia.db
ENV ML_MODEL_PATH=/app/ovia-ML/models/isl_baseline_model.pkl
ENV ML_LABELS_PATH=/app/ovia-ML/models/isl_classes.json

# Backend port
EXPOSE 8000

# Start FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]