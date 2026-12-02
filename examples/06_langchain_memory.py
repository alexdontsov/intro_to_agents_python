"""Глава 6: память диалога и структурированный ответ.

checkpointer + thread_id сохраняют историю между вызовами.
response_format заставляет агента вернуть валидный Pydantic-объект.
"""

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field

from config import langchain_model
from shop import SYSTEM_PROMPT, get_order, search_products


class ShopAnswer(BaseModel):
    summary: str = Field(description="Краткий ответ пользователю по-русски")
    used_tools: list[str] = Field(description="Имена инструментов, которые реально пригодились")
    needs_followup: bool = Field(description="Нужно ли уточнение у пользователя")


@tool
def search_products_tool(query: str) -> str:
    """Ищет товары в каталоге DCORP Shop по названию, категории или артикулу."""
    return search_products(query)


@tool
def get_order_tool(order_id: str) -> str:
    """Возвращает статус заказа по номеру вида A-1001."""
    return get_order(order_id)


def main() -> None:
    agent = create_agent(
        model=langchain_model(),
        tools=[search_products_tool, get_order_tool],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
        response_format=ShopAnswer,
    )
    config = {"configurable": {"thread_id": "demo-user-1"}}

    first = agent.invoke(
        {"messages": [{"role": "user", "content": "Какой статус у заказа A-1001?"}]},
        config=config,
    )
    print("Ход 1:", first["structured_response"])

    second = agent.invoke(
        {"messages": [{"role": "user", "content": "А какие наушники у вас есть?"}]},
        config=config,
    )
    print("Ход 2:", second["structured_response"])

    third = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Напомни, какой заказ я спрашивал в начале разговора?",
                }
            ]
        },
        config=config,
    )
    print("Ход 3:", third["structured_response"])


if __name__ == "__main__":
    main()
