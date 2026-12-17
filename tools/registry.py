from tools.calculator import calculate
from tools.datetime_tool import get_current_datetime
from tools.task_manager import (
    add_task, list_all_tasks, restore_task,
    mark_task_complete, delete_task, list_deleted_tasks,
    update_task_title, update_task_priority, mark_task_not_complete
)

TOOLS = {
    "calculate": calculate,
    "get_current_datetime": get_current_datetime,
    "add_task": add_task,
    "list_all_tasks": list_all_tasks,
    "mark_task_complete": mark_task_complete,
    "delete_task": delete_task,
    "restore_task": restore_task,
    "list_deleted_tasks": list_deleted_tasks,
    "update_task_title": update_task_title,
    "update_task_priority": update_task_priority,
    "mark_task_not_complete": mark_task_not_complete
}