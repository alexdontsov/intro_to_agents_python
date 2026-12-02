"""Игрушечный магазин Shop.

Все данные лежат в памяти: так примеры запускаются без внешних API,
кроме самого вызова языковой модели.
"""

from __future__ import annotations

import json
from typing import Any

PRODUCTS: dict[str, dict[str, Any]] = {
    "sku-101": {
        "name": "Наушники DCORP Air",
        "price": 12990,
        "stock": 7,
        "category": "аудио",
    },
    "sku-202": {
        "name": "Клавиатура DCORP Key",
        "price": 8490,
        "stock": 3,
        "category": "периферия",
    },
    "sku-303": {
        "name": "Мышь DCORP Click",
        "price": 2990,
        "stock": 0,
        "category": "периферия",
    },
    "sku-404": {
        "name": "Монитор DCORP View 27",
        "price": 24990,
        "stock": 2,
        "category": "мониторы",
    },
}

ORDERS: dict[str, dict[str, Any]] = {
    "A-1001": {
        "status": "shipped",
        "city": "Москва",
        "items": [{"sku": "sku-101", "qty": 1}],
    },
    "A-1002": {
        "status": "processing",
        "city": "Казань",
        "items": [
            {"sku": "sku-202", "qty": 1},
            {"sku": "sku-303", "qty": 2},
        ],
    },
    "A-1003": {
        "status": "delivered",
        "city": "Новосибирск",
        "items": [{"sku": "sku-404", "qty": 1}],
    },
}

DELIVERY_ETA_DAYS = {
    "москва": 1,
    "санкт-петербург": 2,
    "казань": 3,
    "новосибирск": 5,
    "владивосток": 8,
}


def search_products(query: str) -> str:
    """Ищет товары по названию, категории или артикулу."""
    needle = query.casefold().strip()
    hits = []
    for sku, product in PRODUCTS.items():
        haystack = " ".join([sku, product["name"], product["category"]]).casefold()
        if needle in haystack:
            hits.append({"sku": sku, **product})
    if not hits:
        return json.dumps({"found": False, "items": []}, ensure_ascii=False)
    return json.dumps({"found": True, "items": hits}, ensure_ascii=False)


def get_product(sku: str) -> str:
    """Возвращает карточку товара по артикулу."""
    product = PRODUCTS.get(sku)
    if product is None:
        return json.dumps({"error": f"Товар {sku} не найден"}, ensure_ascii=False)
    return json.dumps({"sku": sku, **product}, ensure_ascii=False)


def get_order(order_id: str) -> str:
    """Возвращает статус заказа по номеру."""
    order = ORDERS.get(order_id)
    if order is None:
        return json.dumps({"error": f"Заказ {order_id} не найден"}, ensure_ascii=False)
    return json.dumps({"order_id": order_id, **order}, ensure_ascii=False)


def calculate_total(items_json: str) -> str:
    """Считает сумму заказа и проверяет остатки.

    items_json: JSON-массив вида [{"sku": "sku-101", "qty": 2}, ...]
    """
    try:
        items = json.loads(items_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "items_json должен быть JSON-массивом"}, ensure_ascii=False)

    if not isinstance(items, list) or not items:
        return json.dumps({"error": "Передайте непустой список позиций"}, ensure_ascii=False)

    lines = []
    total = 0
    for raw in items:
        sku = raw.get("sku")
        qty = raw.get("qty", 1)
        product = PRODUCTS.get(sku)
        if product is None:
            return json.dumps({"error": f"Товар {sku} не найден"}, ensure_ascii=False)
        if not isinstance(qty, int) or qty < 1:
            return json.dumps({"error": f"Некорректное количество для {sku}"}, ensure_ascii=False)
        if product["stock"] < qty:
            return json.dumps(
                {
                    "error": f"Недостаточно {sku}: нужно {qty}, на складе {product['stock']}",
                },
                ensure_ascii=False,
            )
        line_total = product["price"] * qty
        total += line_total
        lines.append(
            {
                "sku": sku,
                "name": product["name"],
                "qty": qty,
                "price": product["price"],
                "line_total": line_total,
            }
        )

    return json.dumps({"lines": lines, "total": total, "currency": "RUB"}, ensure_ascii=False)


def get_delivery_eta(city: str) -> str:
    """Оценивает срок доставки в рабочих днях."""
    eta = DELIVERY_ETA_DAYS.get(city.casefold().strip())
    if eta is None:
        return json.dumps(
            {
                "city": city,
                "eta_days": 7,
                "note": "Город не в справочнике, используем средний срок 7 дней",
            },
            ensure_ascii=False,
        )
    return json.dumps({"city": city, "eta_days": eta}, ensure_ascii=False)


TOOL_IMPLEMENTATIONS = {
    "search_products": search_products,
    "get_product": get_product,
    "get_order": get_order,
    "calculate_total": calculate_total,
    "get_delivery_eta": get_delivery_eta,
}

OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": (
                "Ищет товары в каталоге DCORP Shop по названию, категории "
                "или артикулу. Вызывай, когда пользователь спрашивает "
                "«какие есть наушники», «есть ли мышь», «покажи мониторы»."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Короткий поисковый запрос, например «наушники» или «sku-101».",
                    }
                },
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_product",
            "description": "Возвращает точную карточку товара по артикулу SKU.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sku": {
                        "type": "string",
                        "description": "Артикул вида sku-101.",
                    }
                },
                "required": ["sku"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": (
                "Возвращает статус заказа по номеру. Номер выглядит как A-1001. "
                "Не выдумывай статусы: если заказа нет, инструмент вернёт ошибку."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Номер заказа, например A-1001.",
                    }
                },
                "required": ["order_id"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_total",
            "description": (
                "Считает сумму заказа и проверяет остатки на складе. "
                "Передавай позиции как JSON-строку."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "items_json": {
                        "type": "string",
                        "description": (
                            'JSON-массив позиций: [{"sku": "sku-101", "qty": 2}].'
                        ),
                    }
                },
                "required": ["items_json"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_delivery_eta",
            "description": "Оценивает срок доставки в рабочих днях для указанного города.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Город доставки, например Москва или Казань.",
                    }
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
]

SYSTEM_PROMPT = """
Ты — ассистент интернет-магазина DCORP Shop.
Отвечай по-русски, коротко и по делу.
Цены и статусы заказов бери только из инструментов, не выдумывай.
Если инструмента не хватает данных, скажи об этом прямо.
Цены указывай в рублях.
""".strip()
