from database.db import get_connection

def return_formatted_task(column: tuple):
    return {
            "id": column[0],
            "title": column[1],
            "priority": column[2],
            "completed": bool(column[3]),
            "deleted": bool(column[4])
        }

def add_task(title: str, priority: int = 3):
    if not isinstance(title, str):
        raise TypeError("Task title must be a string.")

    if not isinstance(priority, int) or isinstance(priority, bool):
        raise TypeError("Priority must be an integer.")
    
    if not title.strip():
        raise ValueError("Task title cannot be empty.")

    if not 1 <= priority <= 5:
        raise ValueError("Priority should be in between 1 and 5.")

    title = title.strip()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, priority) VALUES (?, ?)",
            (title, priority)
        )
        task_id = cursor.lastrowid
        
        column = cursor.execute(
            'SELECT * FROM tasks WHERE id = ?',
            (task_id,)
        ).fetchone()

        return return_formatted_task(column=column)

def list_all_tasks():
    with get_connection() as connection:
        cursor = connection.cursor()
        columns = cursor.execute('SELECT * FROM tasks WHERE deleted = ?', (0,)).fetchall()
        tasks = [return_formatted_task(column) for column in columns]
        return tasks

def mark_task_complete(task_id: int):
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE tasks
            SET completed = ?
            WHERE id = ? AND deleted = ?
            """,
            (1, task_id, 0)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("We cannot update a deleted task.")

        column = cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return return_formatted_task(column)

def delete_task(task_id: int):
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE tasks
            SET deleted = ?
            WHERE id = ? AND deleted = ?
            """,
            (1, task_id, 0)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("Task has already been deleted.")

        column = cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return return_formatted_task(column)

def restore_task(task_id: int):
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE tasks
            SET deleted = ?
            WHERE id = ? AND deleted = ?
            """,
            (0, task_id, 1)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("Task has already been restored.")

        column = cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return return_formatted_task(column)

def list_deleted_tasks():
    with get_connection() as connection:
        cursor = connection.cursor()
        columns = cursor.execute(
            'SELECT * FROM tasks WHERE deleted = ?', 
            (1,)
        ).fetchall()
        tasks = [return_formatted_task(column) for column in columns]
        return tasks

def update_task_title(task_id: int, new_title: str):
    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    if not isinstance(new_title, str):
        raise TypeError("Task title must be a string.")

    if not new_title.strip():
        raise ValueError("Task title cannot be empty.")

    new_title = new_title.strip()

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE tasks
            SET title = ?
            WHERE id = ? AND deleted = ?
            """,
            (new_title, task_id, 0)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()
            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("We cannot update the title of a deleted task.")

        column = cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return return_formatted_task(column)

def update_task_priority(task_id: int, priority: int):

    if not isinstance(priority, int) or isinstance(priority, bool):
        raise TypeError("Priority must be an integer.")

    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    if not 1 <= priority <= 5:
        raise ValueError("Priority should be in between 1 and 5.")
    
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE tasks
            SET priority = ?
            WHERE id = ? AND deleted = ?
            """,
            (priority, task_id, 0)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("We cannot update the priority of a deleted task.")

        column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

        return return_formatted_task(column)

def mark_task_not_complete(task_id: int):

    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE tasks
            SET completed = ?
            WHERE id = ? AND deleted = ?
            """,
            (0, task_id, 0)
        )

        if cursor.rowcount == 0:
            column = cursor.execute(
                'SELECT * FROM tasks WHERE id = ?',
                (task_id,)
            ).fetchone()

            if column is None:
                raise KeyError(f"No task with id: {task_id} found.")

            raise ValueError("We cannot update the completeness of a deleted task.")

        column = cursor.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

        return return_formatted_task(column)

def get_task_by_id(task_id: int):

    if not isinstance(task_id, int) or isinstance(task_id, bool):
        raise TypeError("Task ID must be an integer.")

    with get_connection() as connection:
        cursor = connection.cursor()

        column = cursor.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if column is None:
            raise KeyError(
                f"No task with id: {task_id} found."
            )

        return return_formatted_task(column=column)