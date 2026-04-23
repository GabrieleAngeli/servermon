.PHONY: up down build logs test-api test-core shell-api shell-core migrate

up:
	docker compose up --build

down:
	docker compose down -v

build:
	docker compose build

logs:
	docker compose logs -f

logs-api:
	docker compose logs -f api

logs-core:
	docker compose logs -f core

test-api:
	docker compose run --rm api pytest tests/ -v

test-core:
	docker compose run --rm core pytest tests/ -v

shell-api:
	docker compose run --rm api bash

shell-core:
	docker compose run --rm core bash

migrate:
	docker compose run --rm api python manage.py migrate

rabbitmq-ui:
	@echo "RabbitMQ Management UI: http://localhost:15672 (servermon/servermon)"
