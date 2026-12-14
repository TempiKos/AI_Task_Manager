import sqlite3


def create_database():
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            deadline TEXT
        )
    """)

    # Проверяем наличие столбца is_completed
    cursor.execute("PRAGMA table_info(tasks)")
    columns = [column[1] for column in cursor.fetchall()]

    if "is_completed" not in columns:
        cursor.execute("""
            ALTER TABLE tasks
            ADD COLUMN is_completed INTEGER NOT NULL DEFAULT 0
        """)

    connection.commit()
    connection.close()


def add_task(user_id: int, title: str, deadline: str | None):
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO tasks (user_id, title, deadline)
        VALUES (?, ?, ?)
        """,
        (user_id, title, deadline)
    )

    connection.commit()
    connection.close()


def get_tasks(user_id: int):
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, title, deadline, is_completed
        FROM tasks
        WHERE user_id = ?
        ORDER BY id
        """,
        (user_id,)
    )

    tasks = cursor.fetchall()
    connection.close()

    return tasks


def delete_task(user_id: int, task_id: int):
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, user_id)
    )

    connection.commit()
    deleted = cursor.rowcount
    connection.close()

    return deleted


def complete_task(user_id: int, task_id: int):
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE tasks
        SET is_completed = 1
        WHERE id = ? AND user_id = ? AND is_completed = 0
        """,
        (task_id, user_id)
    )

    connection.commit()
    completed = cursor.rowcount
    connection.close()

    return completed
