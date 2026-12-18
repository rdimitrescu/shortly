FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/

ENV PYTHONPATH=src
ENV PYTHONUNBUFFERED=1

CMD ["uvicorn", "--app-dir", "src", "add_url_api:app", "--host", "0.0.0.0", "--port", "8000"]
