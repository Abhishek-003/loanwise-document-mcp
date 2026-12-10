
FROM python:3.12-slim

# 1. Set the working directory inside the container
WORKDIR /app

# 2. Python environment settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Copy dependency file
COPY requirements.txt .

# 4. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application source code
COPY app/ ./app/

# 6. Document the API port
EXPOSE 8000

# 7. Default command: start FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
