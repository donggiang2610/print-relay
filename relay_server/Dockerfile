FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY relay_app.py .
# Render gán biến PORT khi chạy
CMD ["sh", "-c", "uvicorn relay_app:app --host 0.0.0.0 --port ${PORT:-8080}"]
