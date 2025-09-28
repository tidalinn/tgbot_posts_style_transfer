.PHONY: *


CONTAINER_NAME := tgbot_posts_style_transfer


# --- SERVICE ---

run.bot:
	python -m src.bot


# --- DOCKER ---

run.prod:
	docker-compose up --build


# --- FINETUNING ---

scrap.posts:
	docker exec -it $(CONTAINER_NAME) python -m src.train.scrapper

run.tuning:
	docker exec -it $(CONTAINER_NAME) python -m src.train.finetuner
