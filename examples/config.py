"""Общие настройки примеров: модель, клиент, загрузка .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
BASE_URL = os.getenv("OPENAI_BASE_URL")


def openai_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key and not BASE_URL:
        raise RuntimeError(
            "Не найден OPENAI_API_KEY. Скопируйте examples/.env.example в examples/.env "
            "или поднимите локальное окружение: docker compose up -d --build"
        )
    kwargs: dict[str, str] = {"api_key": api_key or "local"}
    if BASE_URL:
        kwargs["base_url"] = BASE_URL
    return OpenAI(**kwargs)


def langchain_model():
    """Чат-модель для create_agent: облако OpenAI или локальный OpenAI-совместимый endpoint."""
    from langchain_openai import ChatOpenAI

    kwargs: dict[str, str] = {
        "model": MODEL,
        "api_key": os.getenv("OPENAI_API_KEY") or "local",
    }
    if BASE_URL:
        kwargs["base_url"] = BASE_URL
    return ChatOpenAI(**kwargs)


def langchain_model_id() -> str:
    """Строковый идентификатор. Для локального endpoint используйте langchain_model()."""
    if ":" in MODEL:
        return MODEL
    return f"openai:{MODEL}"
