FROM python:3.11-slim

WORKDIR /app

# System deps for mysql-connector-python build (if needed) kept minimal
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev gcc pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# gunicorn for a production-style run; app.py's __main__ block still works for local dev
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
