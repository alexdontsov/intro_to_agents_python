"""Глава 4: несколько независимых вопросов в одном сообщении.

Модель часто вызывает инструменты параллельно: статус заказа
и поиск товара не зависят друг от друга.
"""

from agent_loop import run_agent
from config import MODEL, openai_client
from shop import OPENAI_TOOLS, SYSTEM_PROMPT, TOOL_IMPLEMENTATIONS


def main() -> None:
    client = openai_client()
    question = (
        "Два вопроса сразу: какой статус у заказа A-1002 "
        "и есть ли в наличии мышь DCORP Click?"
    )
    print("Вопрос:", question)
    run_agent(
        client,
        model=MODEL,
        user_message=question,
        tools=OPENAI_TOOLS,
        implementations=TOOL_IMPLEMENTATIONS,
        system_prompt=SYSTEM_PROMPT,
    )


if __name__ == "__main__":
    main()
