"""Глава 2: один цикл Function Calling без полноценного агента.

Модель просит вызвать get_order, мы исполняем функцию локально
и возвращаем результат вторым запросом.
"""

import json

from config import MODEL, openai_client
from shop import OPENAI_TOOLS, SYSTEM_PROMPT, get_order


def main() -> None:
    client = openai_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Какой статус у заказа A-1001?"},
    ]

    first = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=OPENAI_TOOLS,
        tool_choice="auto",
    )
    assistant = first.choices[0].message
    messages.append(assistant)

    print("Первый ответ модели:")
    print("content:", assistant.content)
    print("tool_calls:", assistant.tool_calls)

    if not assistant.tool_calls:
        print("\nМодель ответила текстом и инструмент не понадобился.")
        print(assistant.content)
        return

    for call in assistant.tool_calls:
        args = json.loads(call.function.arguments)
        print(f"\nИсполняем {call.function.name} с аргументами {args}")
        if call.function.name != "get_order":
            output = json.dumps({"error": "В этом примере обрабатываем только get_order"})
        else:
            output = get_order(**args)
        print("Результат инструмента:", output)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": call.id,
                "content": output,
            }
        )

    second = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=OPENAI_TOOLS,
    )
    print("\nФинальный ответ:")
    print(second.choices[0].message.content)


if __name__ == "__main__":
    main()
