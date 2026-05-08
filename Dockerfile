# Dockerfile
# ----------
# Packages the entire app into a container so anyone can run it
# with one command — no Python/Tesseract install needed on their machine.
#
# Build:  docker build -t doc-extraction .
# Run:    docker-compose up

# Use official Python 3.11 slim image as base
FROM python:3.11-slim

# ── Install system dependencies ───────────────────────────────────────────────
# tesseract-ocr: the OCR engine (required by pytesseract)
# libgl1: needed by Pillow for image processing
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*    

# ── Set working directory ─────────────────────────────────────────────────────
WORKDIR /app

# ── Copy and install Python dependencies ─────────────────────────────────────
# Copy requirements first (Docker caches this layer if requirements don't change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application code ─────────────────────────────────────────────────────
COPY . .

# ── Create uploads directory ──────────────────────────────────────────────────
RUN mkdir -p uploads logs

# ── Expose ports ──────────────────────────────────────────────────────────────
# FastAPI runs on 8000, Streamlit on 8501
EXPOSE 8000 8501

# ── Default command: start FastAPI ────────────────────────────────────────────
# docker-compose.yml handles starting both services
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
