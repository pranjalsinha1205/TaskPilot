CALCULATOR_TOOL = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": (
            "Perform an arithmetic operation on two numbers. "
            "Use this tool for addition, subtraction, multiplication, or division."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["add", "subtract", "multiply", "divide"],
                    "description": "The arithmetic operation to perform."
                },
                "a": {
                    "type": "number",
                    "description": "The first number."
                },
                "b": {
                    "type": "number",
                    "description": "The second number."
                }
            },
            "required": ["operation", "a", "b"],
            "additionalProperties": False
        }
    }
}

DATETIME_TOOL = {
    "type": "function",
    "function": {
        "name": "get_current_datetime",
        "description": (
            "Get the current local date and time, including timezone. "
            "Use this tool to find the time, date, time in detail and such when prompted by user."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
}

ADD_TASK_TOOL = {
    "type": "function",
    "function": {
        "name": "add_task",
        "description": (
            "Add a task to the task list. "
            "Use this tool when the user wants to create a task."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "name of the task"
                },
                "priority": {
                    "type": "integer",
                    "description": "Priority of the task, from 1 (lowest) to 5 (highest).",
                    "minimum": 1,
                    "maximum": 5,
                    "default": 3
                }
            },
            "required": ["title"],
            "additionalProperties": False
        }
    }
}

LIST_ALL_TASKS_TOOL = {
    "type": "function",
    "function": {
        "name": "list_all_tasks",
        "description": (
            "This lists all the tasks "
            "present in our task list. "
            "Use this to list all the tasks."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
}

MARK_TASK_COMPLETE_TOOL = {
    "type": "function",
    "function": {
        "name": "mark_task_complete",
        "description": (
            "Marks a scheduled task complete. "
            "Use this to mark a task complete."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "id of the task"
                }
            },
            "required": ["task_id"],
            "additionalProperties": False            
        }
    }
}

DELETE_TASK_TOOL = {
    "type": "function",
    "function": {
        "name": "delete_task",
        "description": (
            "Deletes a scheduled task. "
            "Use this to delete a task."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "id of the task"
                }
            },
            "required": ["task_id"],
            "additionalProperties": False            
        }
    }
}

RESTORE_TASK_TOOL = {
    "type": "function",
    "function": {
        "name": "restore_task",
        "description": (
            "Restores a deleted task. "
            "Use this to restore a deleted task."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "id of the task"
                }
            },
            "required": ["task_id"],
            "additionalProperties": False            
        }
    }
}

LIST_DELETED_TASKS_TOOL = {
    "type": "function",
    "function": {
        "name": "list_deleted_tasks",
        "description": (
            "This lists all the deleted tasks "
            "present in our task list. "
            "Use this to list all the deleted tasks."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
}

UPDATE_TASK_TITLE_TOOL = {
    "type": "function",
    "function": {
        "name": "update_task_title",
        "description": (
            "Update the title of a task in the task list. "
            "Use this tool when the user wants to " 
            "update the task title."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "the id of a task"
                },
                "new_title": {
                    "type": "string",
                    "description": "name of the task"
                }
            },
            "required": ["task_id", "new_title"],
            "additionalProperties": False
        }
    }
}

UPDATE_TASK_PRIORITY_TOOL = {
    "type": "function",
    "function": {
        "name": "update_task_priority",
        "description": (
            "Update the priority of a task in the task list. "
            "Use this tool when the user wants to update a task priority."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "the id of a task"
                },
                "priority": {
                    "type": "integer",
                    "description": "New priority of the task, from 1 (lowest) to 5 (highest).",
                    "minimum": 1,
                    "maximum": 5
                }
            },
            "required": ["task_id", "priority"],
            "additionalProperties": False
        }
    }
}

MARK_TASK_NOT_COMPLETE_TOOL = {
    "type": "function",
    "function": {
        "name": "mark_task_not_complete",
        "description": (
            "Marks a scheduled completed task not complete. "
            "Use this to mark a scheduled completed task not complete."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {
                    "type": "integer",
                    "description": "id of the task"
                }
            },
            "required": ["task_id"],
            "additionalProperties": False            
        }
    }
}

ALL_TOOLS = [
    CALCULATOR_TOOL,
    DATETIME_TOOL,
    ADD_TASK_TOOL,
    LIST_ALL_TASKS_TOOL,
    MARK_TASK_COMPLETE_TOOL,
    DELETE_TASK_TOOL,
    RESTORE_TASK_TOOL,
    LIST_DELETED_TASKS_TOOL,
    UPDATE_TASK_TITLE_TOOL,
    UPDATE_TASK_PRIORITY_TOOL,
    MARK_TASK_NOT_COMPLETE_TOOL
]