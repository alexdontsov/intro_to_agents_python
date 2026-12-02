COMPOSE = docker compose
EXAMPLE ?= 03_agent_loop.py

.PHONY: up down logs shell example pull

up:
	$(COMPOSE) up -d --build

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f ollama app

shell:
	$(COMPOSE) exec app bash

example:
	$(COMPOSE) exec app python $(EXAMPLE)

pull:
	$(COMPOSE) run --rm model-pull
