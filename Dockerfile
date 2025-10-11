FROM python:3.10-slim

WORKDIR /app

RUN apt update && \
    apt install -y make && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
