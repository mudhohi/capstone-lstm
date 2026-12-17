FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for psycopg2 & TensorFlow
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/ml_services/requirements.txt
RUN pip install --no-cache-dir -r /app/ml_services/requirements.txt

# Salin main.py dan artefak model ke /app/ml_services agar path relatif "ml_services/models/..." tetap cocok
COPY . /app/ml_services/

EXPOSE 7860

CMD ["uvicorn", "ml_services.main:app", "--host", "0.0.0.0", "--port", "7860"]
