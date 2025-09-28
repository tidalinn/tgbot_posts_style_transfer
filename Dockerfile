FROM python:3.12-slim

WORKDIR /app

RUN apt update && apt install -y make && \
    rm -rf /var/lib/apt/lists/*

COPY requirements/requirements-cpu.txt requirements/requirements-cpu.txt
RUN pip install --no-cache-dir -r requirements/requirements-cpu.txt

COPY requirements/requirements-base.txt requirements/requirements-base.txt
RUN pip install --no-cache-dir -r requirements/requirements-base.txt

RUN apt-get autoremove -y && apt-get clean && rm -rf ~/.cache/pip

COPY . .
