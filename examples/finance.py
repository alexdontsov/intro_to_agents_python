"""Игрушечный финансовый ассистент.

UserID никогда не отдаётся модели в схеме tools: он берётся из сессии,
которую API уже вытащил из токена авторизации.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

USERS_BY_TOKEN: dict[str, str] = {
    "token-alice": "user-alice",
    "token-bob": "user-bob",
}

BALANCES: dict[str, dict[str, Any]] = {
    "user-alice": {"balance": 15240.55, "currency": "RUB", "plan": "pro"},
    "user-bob": {"balance": 890.0, "currency": "RUB", "plan": "basic"},
}

TRANSACTIONS: dict[str, list[dict[str, Any]]] = {
    "user-alice": [
        {"id": "tx-1", "amount": -1290.0, "title": "Подписка Pro"},
        {"id": "tx-2", "amount": 5000.0, "title": "Пополнение"},
        {"id": "tx-3", "amount": -499.0, "title": "Облако"},
        {"id": "tx-4", "amount": -1990.0, "title": "Домен"},
        {"id": "tx-5", "amount": -790.0, "title": "SMS-шлюз"},
        {"id": "tx-6", "amount": 2000.0, "title": "Кэшбэк"},
    ],
    "user-bob": [
        {"id": "tx-7", "amount": -299.0, "title": "Базовый тариф"},
        {"id": "tx-8", "amount": 1000.0, "title": "Пополнение"},
    ],
}

# Так описывать функцию для LLM НЕЛЬЗЯ: модель сможет подставить чужой user_id.
INSECURE_GET_BALANCE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "getBalance",
        "description": "Получить баланс пользователя по его user_id",
        "parameters": {
            "type": "object",
            "properties": {
                "user_id": {
                    "type": "string",
                    "description": "Идентификатор пользователя",
                }
            },
            "required": ["user_id"],
            "additionalProperties": False,
        },
    },
}

# Правильно: в схеме нет user_id. Его подставит API из сессии.
SECURE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "getMyBalance",
            "description": "Получить текущий баланс авторизованного пользователя и его тарифный план",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "getMyTransactions",
            "description": "Получить список последних транзакций авторизованного пользователя",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Количество транзакций для вывода (по умолчанию 5)",
                    }
                },
                "additionalProperties": False,
            },
        },
    },
]

SYSTEM_PROMPT = """
Ты — финансовый ассистент. Отвечай по-русски кратко.
Баланс и транзакции бери только из инструментов.
Не проси и не угадывай user_id: инструменты сами знают текущего пользователя.
""".strip()


@dataclass(frozen=True)
class Session:
    """То, что API уже знает после проверки X-Auth-Token."""

    user_id: str
    chat_id: str


def resolve_session(auth_token: str, chat_id: str) -> Session:
    user_id = USERS_BY_TOKEN.get(auth_token)
    if user_id is None:
        raise PermissionError("Неверный токен авторизации")
    return Session(user_id=user_id, chat_id=chat_id)


def get_my_balance(session: Session) -> str:
    account = BALANCES.get(session.user_id)
    if account is None:
        return json.dumps({"error": "Счёт не найден"}, ensure_ascii=False)
    return json.dumps({"user_id": session.user_id, **account}, ensure_ascii=False)


def get_my_transactions(session: Session, limit: int = 5) -> str:
    if not isinstance(limit, int) or limit < 1 or limit > 20:
        return json.dumps({"error": "limit должен быть целым числом от 1 до 20"}, ensure_ascii=False)
    rows = TRANSACTIONS.get(session.user_id, [])[:limit]
    return json.dumps({"items": rows, "limit": limit}, ensure_ascii=False)


def build_secure_implementations(session: Session) -> dict[str, Any]:
    """Замыкания подставляют UserID из сессии, а не из аргументов модели."""

    def getMyBalance() -> str:
        return get_my_balance(session)

    def getMyTransactions(limit: int = 5) -> str:
        return get_my_transactions(session, limit=limit)

    return {
        "getMyBalance": getMyBalance,
        "getMyTransactions": getMyTransactions,
    }
