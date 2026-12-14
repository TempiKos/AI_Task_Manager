from datetime import date

from google import genai
from google.genai import types

from config import GEMINI_API_KEY


client = genai.Client(api_key=GEMINI_API_KEY)


async def extract_tasks(message: str) -> str:
    today = date.today().isoformat()

    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"""
        Ты помощник для управления задачами.

        Сегодняшняя дата: {today}.

        Проанализируй сообщение пользователя и выдели задачи,
        которые он хочет выполнить.

        Верни результат строго в формате JSON:

        {{
            "tasks": [
                {{
                    "title": "Название задачи",
                    "deadline": "2026-12-15"
                }}
            ]
        }}

        Правила:
        1. Не добавляй задачи, которых нет в сообщении.
        2. Если срок указан относительно текущей даты,
           преобразуй его в конкретную дату.
        3. Используй формат YYYY-MM-DD.
        4. Если пользователь указал время,
           используй формат YYYY-MM-DD HH:MM.
        5. Если срок не указан, верни null.
        6. Если задач нет, верни пустой список.
        7. Не придумывай время, если пользователь его не указал.
        8. Для дней недели выбирай ближайшую будущую дату,
           соответствующую указанному дню.

        Сообщение пользователя:
        {message}
        """,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    return response.text