FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY checkout_web ./checkout_web

EXPOSE 8080
CMD ["python", "-m", "uvicorn", "checkout_web.main:app", "--host", "0.0.0.0", "--port", "8080"]
