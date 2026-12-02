"""Глава 5: тот же магазинный агент, но через LangChain create_agent.

Сравните с 03_agent_loop.py: контракт инструментов тот же,
а цикл, разбор tool_calls и ToolMessage берёт на себя фреймворк.
"""

from langchain.agents import create_agent
from langchain.tools import tool

from config import langchain_model
from shop import (
    SYSTEM_PROMPT,
    calculate_total,
    get_delivery_eta,
    get_order,
    get_product,
    search_products,
)


@tool
def search_products_tool(query: str) -> str:
    """Ищет товары в каталоге DCORP Shop по названию, категории или артикулу."""
    return search_products(query)


@tool
def get_product_tool(sku: str) -> str:
    """Возвращает точную карточку товара по артикулу SKU."""
    return get_product(sku)


@tool
def get_order_tool(order_id: str) -> str:
    """Возвращает статус заказа по номеру вида A-1001."""
    return get_order(order_id)


@tool
def calculate_total_tool(items_json: str) -> str:
    """Считает сумму заказа. items_json: JSON-массив [{"sku": "sku-101", "qty": 1}]."""
    return calculate_total(items_json)


@tool
def get_delivery_eta_tool(city: str) -> str:
    """Оценивает срок доставки в рабочих днях для указанного города."""
    return get_delivery_eta(city)


def print_trace(messages: list) -> None:
    for message in messages:
        role = message.__class__.__name__
        if getattr(message, "tool_calls", None):
            names = [call["name"] for call in message.tool_calls]
            print(f"{role}: tool_calls={names}")
            continue
        content = getattr(message, "content", "")
        if content:
            print(f"{role}: {content}")


def main() -> None:
    agent = create_agent(
        model=langchain_model(),
        tools=[
            search_products_tool,
            get_product_tool,
            get_order_tool,
            calculate_total_tool,
            get_delivery_eta_tool,
        ],
        system_prompt=SYSTEM_PROMPT,
    )

    question = (
        "Мне нужны наушники и клавиатура, по одной штуке. "
        "Сколько это будет стоить и за сколько дней приедет в Казань?"
    )
    print("Вопрос:", question)
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print("\nТрассировка:")
    print_trace(result["messages"])
    print("\nФинальный ответ:")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
