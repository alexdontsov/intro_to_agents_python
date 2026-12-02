"""Глава 8: роутер инструментов при большом каталоге функций.

Дешёвая модель (или тот же endpoint с коротким промптом) выбирает
нужную группу. В основной вызов уходит только мини-набор tools.
"""

from __future__ import annotations

import json

from agent_loop import run_agent
from config import MODEL, openai_client
from shop import SYSTEM_PROMPT, TOOL_IMPLEMENTATIONS

# Мастер-группы: в первом ходе модель видит только их описания.
MASTER_GROUPS = {
    "catalog": {
        "description": "Поиск товаров, карточки SKU, расчёт корзины",
        "tools": ["search_products", "get_product", "calculate_total"],
    },
    "orders": {
        "description": "Статусы заказов покупателя",
        "tools": ["get_order"],
    },
    "delivery": {
        "description": "Сроки доставки по городам",
        "tools": ["get_delivery_eta"],
    },
}

TOOL_BUILDERS = {
    "search_products": lambda: {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Ищет товары по названию, категории или артикулу",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
    "get_product": lambda: {
        "type": "function",
        "function": {
            "name": "get_product",
            "description": "Карточка товара по SKU",
            "parameters": {
                "type": "object",
                "properties": {"sku": {"type": "string"}},
                "required": ["sku"],
                "additionalProperties": False,
            },
        },
    },
    "get_order": lambda: {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": "Статус заказа по номеру A-1001",
            "parameters": {
                "type": "object",
                "properties": {"order_id": {"type": "string"}},
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    "calculate_total": lambda: {
        "type": "function",
        "function": {
            "name": "calculate_total",
            "description": "Считает сумму корзины. items_json — JSON-массив позиций",
            "parameters": {
                "type": "object",
                "properties": {"items_json": {"type": "string"}},
                "required": ["items_json"],
                "additionalProperties": False,
            },
        },
    },
    "get_delivery_eta": lambda: {
        "type": "function",
        "function": {
            "name": "get_delivery_eta",
            "description": "Оценка срока доставки в рабочих днях",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
}


def select_groups(client, question: str) -> list[str]:
    catalog = {
        name: meta["description"]
        for name, meta in MASTER_GROUPS.items()
    }
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты роутер инструментов. Верни JSON вида "
                    '{"groups": ["catalog", "delivery"]}. '
                    f"Доступные группы: {json.dumps(catalog, ensure_ascii=False)}"
                ),
            },
            {"role": "user", "content": question},
        ],
        response_format={"type": "json_object"},
    )
    payload = json.loads(response.choices[0].message.content or "{}")
    groups = payload.get("groups") or []
    return [name for name in groups if name in MASTER_GROUPS]


def tools_for_groups(groups: list[str]) -> list[dict]:
    names: list[str] = []
    for group in groups:
        names.extend(MASTER_GROUPS[group]["tools"])
    # сохраняем порядок без дублей
    unique = list(dict.fromkeys(names))
    return [TOOL_BUILDERS[name]() for name in unique]


def main() -> None:
    client = openai_client()
    question = (
        "Найди наушники и скажи, за сколько дней они приедут в Казань"
    )
    print("Вопрос:", question)

    groups = select_groups(client, question)
    print("Роутер выбрал группы:", groups)

    tools = tools_for_groups(groups)
    print("В основной вызов уйдут tools:", [item["function"]["name"] for item in tools])

    # implementations оставляем полными: лишние всё равно не описаны в tools
    run_agent(
        client,
        model=MODEL,
        user_message=question,
        tools=tools,
        implementations=TOOL_IMPLEMENTATIONS,
        system_prompt=SYSTEM_PROMPT,
        max_rounds=6,
        force_final_answer=True,
    )


if __name__ == "__main__":
    main()
