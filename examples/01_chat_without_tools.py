"""Глава 1: почему обычного чата недостаточно.

Модель уверенно отвечает про заказ A-1001, хотя в контексте нет
реальной базы. Для читателя это демонстрация галлюцинации.
"""

from config import MODEL, openai_client


def main() -> None:
    client = openai_client()
    question = "Какой статус у заказа A-1001 и когда он приедет в Москву?"

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Ты ассистент магазина DCORP Shop. Отвечай уверенно и по-русски.",
            },
            {"role": "user", "content": question},
        ],
    )
    print("Вопрос:", question)
    print("\nОтвет модели без инструментов:\n")
    print(response.choices[0].message.content)
    print(
        "\nОбратите внимание: модель не ходила в базу заказов. "
        "Любые детали статуса и сроков она могла сочинить."
    )


if __name__ == "__main__":
    main()
