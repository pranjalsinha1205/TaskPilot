from tools.task_manager import *
import pytest

def test_add_task(test_database):
    task = add_task("Learn Pytest", 2)

    assert task['title'] == "Learn Pytest"
    assert task['priority'] == 2
    assert task["completed"] is False
    assert task["deleted"] is False

    tasks = list_all_tasks()

    assert len(tasks) == 1
    assert tasks[0]["id"] == task["id"]
    assert tasks[0]["title"] == "Learn Pytest"


def test_add_task_invalid_priority(test_database):
    with pytest.raises(ValueError):
        add_task("Learn pytest", 6)