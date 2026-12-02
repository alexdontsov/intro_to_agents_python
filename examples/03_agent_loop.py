"""Глава 3: полноценный агентный цикл на чистом Python.

Задача требует нескольких инструментов подряд:
найти товар, посчитать сумму, оценить доставку.
"""

from agent_loop import run_agent
from config import MODEL, openai_client
from shop import OPENAI_TOOLS, SYSTEM_PROMPT, TOOL_IMPLEMENTATIONS


def main() -> None:
    client = openai_client()
    question = (
        "Мне нужны наушники и клавиатура, по одной штуке. "
        "Сколько это будет стоить и за сколько дней приедет в Казань?"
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
