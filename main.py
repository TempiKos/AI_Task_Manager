import asyncio
import json
from datetime import datetime

from ai_service import extract_tasks
from database import (
    add_task,
    get_tasks,
    create_database,
    delete_task,
    complete_task
)

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from config import BOT_TOKEN


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# Форматирование сроков выполнения
def format_deadline(deadline):
    if not deadline:
        return "Срок не указан"

    try:
        if len(deadline) == 10:
            date_value = datetime.strptime(deadline, "%Y-%m-%d")
            return date_value.strftime("%d.%m.%Y")

        date_value = datetime.strptime(deadline, "%Y-%m-%d %H:%M")
        return date_value.strftime("%d.%m.%Y в %H:%M")

    except ValueError:
        return deadline


# Команда /start
@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! Я AI Task Manager.\n"
        "Отправь мне сообщение со своими задачами, "
        "и я сохраню их.\n\n"
        "Доступные команды:\n"
        "/tasks — список задач\n"
        "/delete ID — удалить задачу\n"
        "/done ID — завершить задачу"
    )


# Команда /tasks
@dp.message(Command("tasks"))
async def show_tasks_handler(message: Message):
    tasks = get_tasks(message.from_user.id)

    if not tasks:
        await message.answer("У тебя пока нет задач.")
        return

    response = "Твои задачи:\n\n"

    for task in tasks:
        task_id, title, deadline, is_completed = task

        status = "Выполнена" if is_completed else "Не выполнена"

        response += f"№{task_id}. {title}\n"
        response += f"Срок: {format_deadline(deadline)}\n"
        response += f"Статус: {status}\n\n"

    await message.answer(response)


# Команда /delete
@dp.message(Command("delete"))
async def delete_task_handler(message: Message):
    arguments = message.text.split()

    if len(arguments) != 2:
        await message.answer(
            "Использование: /delete ID\n"
            "Например: /delete 10"
        )
        return

    try:
        task_id = int(arguments[1])
    except ValueError:
        await message.answer("ID задачи должен быть числом.")
        return

    deleted = delete_task(
        user_id=message.from_user.id,
        task_id=task_id
    )

    if deleted:
        await message.answer(f"Задача №{task_id} удалена.")
    else:
        await message.answer("Задача не найдена.")


# Команда /done
@dp.message(Command("done"))
async def complete_task_handler(message: Message):
    arguments = message.text.split()

    if len(arguments) != 2:
        await message.answer(
            "Использование: /done ID\n"
            "Например: /done 10"
        )
        return

    try:
        task_id = int(arguments[1])
    except ValueError:
        await message.answer("ID задачи должен быть числом.")
        return

    completed = complete_task(
        user_id=message.from_user.id,
        task_id=task_id
    )

    if completed:
        await message.answer(
            f"Задача №{task_id} отмечена выполненной!"
        )
    else:
        await message.answer(
            "Задача не найдена или уже выполнена."
        )


# Обработка обычных текстовых сообщений
@dp.message(F.text & ~F.text.startswith("/"))
async def tasks_handler(message: Message):
    try:
        result = await extract_tasks(message.text)

        data = json.loads(result)
        tasks = data["tasks"]

        for task in tasks:
            add_task(
                user_id=message.from_user.id,
                title=task["title"],
                deadline=task["deadline"]
            )

        if tasks:
            await message.answer(
                f"Добавлено задач: {len(tasks)}"
            )
        else:
            await message.answer(
                "Не удалось найти задачи в сообщении."
            )

    except Exception as error:
        print(f"Ошибка обработки сообщения: {error}")

        await message.answer(
            "Произошла ошибка при обработке сообщения. "
            "Попробуй ещё раз."
        )


# Запуск бота
async def main():
    create_database()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
