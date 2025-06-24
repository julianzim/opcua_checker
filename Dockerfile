FROM python:3.11-slim

RUN mkdir /app
WORKDIR /app

COPY requirements.txt .

RUN python3 -m pip install -U pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
