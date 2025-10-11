.PHONY: *


# --- SERVICE ---

run.bot:
	python -m src.bot


# --- DOCKER ---

run.prod:
	docker compose up --build
