FROM python:3.12-slim

# Create a non-root user for security
RUN useradd -m -r appuser

WORKDIR /app

# Install dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY app.py .

USER appuser

EXPOSE 8080

# Run with Gunicorn for production-style serving
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app:app"]

