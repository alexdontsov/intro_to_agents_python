"""Глава 7: безопасность финансовых tools и параллельный вызов.

UserID берётся из токена на стороне API и не описан в схеме для LLM.
Запрос «баланс + последние транзакции» обычно даёт два tool_calls сразу.
"""

from agent_loop import run_agent
from config import MODEL, openai_client
from finance import (
    INSECURE_GET_BALANCE_SCHEMA,
    SECURE_TOOLS,
    SYSTEM_PROMPT,
    build_secure_implementations,
    resolve_session,
)


def main() -> None:
    print("Небезопасная схема (так делать нельзя):")
    print(INSECURE_GET_BALANCE_SCHEMA)
    print(
        "\nПроблема: модель сама заполняет user_id и может подставить чужой.\n"
        "Правильный путь — вытащить UserID из X-Auth-Token до вызова LLM.\n"
    )

    # В реальном стенде клиент шлёт ChatID и X-Auth-Token в FastAPI,
    # API ходит в PostgreSQL и достаёт user_id. Здесь это одна функция.
    session = resolve_session(auth_token="token-alice", chat_id="chat-42")
    print(f"Сессия API: user_id={session.user_id}, chat_id={session.chat_id}")

    client = openai_client()
    question = "Покажи мой баланс и последние 5 транзакций"
    print("Вопрос:", question)
    run_agent(
        client,
        model=MODEL,
        user_message=question,
        tools=SECURE_TOOLS,
        implementations=build_secure_implementations(session),
        system_prompt=SYSTEM_PROMPT,
        max_rounds=4,
        force_final_answer=True,
    )


if __name__ == "__main__":
    main()
