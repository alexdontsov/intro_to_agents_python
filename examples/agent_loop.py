"""Минимальный агентный цикл на Chat Completions API.

Модель не исполняет функции сама: она только просит их вызвать.
Цикл крутится, пока в ответе есть tool_calls или пока не упрёмся в лимит.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam


def execute_tool_call(
    name: str,
    arguments_json: str,
    implementations: dict[str, Callable[..., str]],
) -> str:
    function = implementations.get(name)
    if function is None:
        return json.dumps({"error": f"Неизвестный инструмент: {name}"}, ensure_ascii=False)

    try:
        arguments = json.loads(arguments_json or "{}")
    except json.JSONDecodeError:
        return json.dumps({"error": "Модель вернула невалидный JSON в arguments"}, ensure_ascii=False)

    if not isinstance(arguments, dict):
        return json.dumps({"error": "Аргументы должны быть JSON-объектом"}, ensure_ascii=False)

    try:
        result = function(**arguments)
    except TypeError as exc:
        return json.dumps({"error": f"Некорректные аргументы: {exc}"}, ensure_ascii=False)
    except Exception as exc:  # noqa: BLE001 — инструменту лучше вернуть ошибку модели
        return json.dumps({"error": f"Ошибка инструмента {name}: {exc}"}, ensure_ascii=False)

    return result if isinstance(result, str) else json.dumps(result, ensure_ascii=False)


def run_agent(
    client: OpenAI,
    *,
    model: str,
    user_message: str,
    tools: list[dict[str, Any]],
    implementations: dict[str, Callable[..., str]],
    system_prompt: str,
    max_rounds: int = 8,
    force_final_answer: bool = False,
) -> str:
    """Агентный цикл.

    force_final_answer=True на последнем раунде убирает tools из запроса
    и ставит tool_choice="none": модель обязана ответить текстом
    по уже собранным результатам, а не крутить функции дальше.
    """
    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    for round_no in range(1, max_rounds + 1):
        print(f"\n=== Раунд {round_no} ===")
        is_last_round = round_no == max_rounds and force_final_answer
        request_tools = None if is_last_round else tools
        request_tool_choice = "none" if is_last_round else "auto"

        create_kwargs: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "tool_choice": request_tool_choice,
        }
        if request_tools is not None:
            create_kwargs["tools"] = request_tools

        response = client.chat.completions.create(**create_kwargs)
        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            answer = message.content or ""
            print(f"Финальный ответ:\n{answer}")
            return answer

        for call in message.tool_calls:
            print(f"Вызов {call.function.name}({call.function.arguments})")
            output = execute_tool_call(
                call.function.name,
                call.function.arguments,
                implementations,
            )
            print(f"Результат: {output}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": output,
                }
            )

    return "Агент упёрся в лимит раундов. Сузьте задачу или увеличьте max_rounds."
