import os
import inspect

from dotenv import load_dotenv
from groq import Groq

import json

from tools.schemas import (
    CALCULATOR_TOOL, DATETIME_TOOL,
    ADD_TASK_TOOL, LIST_ALL_TASKS_TOOL,
    MARK_TASK_COMPLETE_TOOL, DELETE_TASK_TOOL,
    RESTORE_TASK_TOOL, LIST_DELETED_TASKS_TOOL,
    UPDATE_TASK_TITLE_TOOL, UPDATE_TASK_PRIORITY_TOOL,
    MARK_TASK_NOT_COMPLETE_TOOL
)
from tools.registry import TOOLS
from tools.task_manager import get_task_by_id

from database.db import initialize_database

from scheduler.engine import (
    execute_plan, 
    validate_execution_graph,
    ActionRequiresConfirmation
)

from planner.planner import generate_plan
from planner.validator import validate_plan

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL")

client = Groq(api_key=api_key)

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are TaskPilot, a helpful AI assistant. "
        "When a user asks you to perform arithmetic, "
        "use the calculate tool. Do not calculate mentally."
        "When the users asks for the current date or time, "
        "use the get_current_datetime tool. "
        "For all task-related requests, use the appropriate task tool. "
        "Never assume the current state of the task list from conversation history. "
        "When asked to complete a task, always call mark_task_complete, "
        "even if you believe the task ID does not exist. "
        "Report success or failure based on the actual tool result. "
        "Never claim to have checked or verified task data unless "
        "you have called the relevant tool during the current request. "
        "Never restore a deleted task automatically "
        "just to perform another operation on it. "
        "If the user requests an update to a deleted task, "
        "explain that it must be restored first and ask for confirmation."
    )
}

MAX_RETRIES = 2

CONFIRMATION_REQUIRED = {
    "delete_task",
}

pending_action = None
pending_plan = None

def requires_confirmation(tool_name):
    return tool_name in CONFIRMATION_REQUIRED

def action_executor(action):
    tool_name = action['tool']

    if requires_confirmation(tool_name):
        raise ActionRequiresConfirmation()

    arguments = action['arguments']
    return execute_tool(tool_name, json.dumps(arguments))

def run_planned_request(user_request):
    global pending_plan

    plan = generate_plan(user_request=user_request)

    actions = validate_plan(plan)

    validate_execution_graph(actions)

    result = execute_plan(
        planned_actions=actions,
        action_executor=action_executor
    )

    pending = next(
        (
            action for action in result
            if action['status'] == 'waiting_for_confirmation'
        ),
        None
    )

    if pending:
        pending_plan = result
        return result

    return result

def resume_planned_request(confirmed: bool):
    global pending_plan

    if pending_plan is None:
        raise ValueError("There is no pending plan to resume.")

    waiting_action = next(
        (
            action for action in pending_plan
            if action['status'] == 'waiting_for_confirmation'
        ),
        None
    )

    if waiting_action is None:
        raise ValueError("No action is waiting for confirmation.")

    if confirmed:
        try:
            result = execute_tool(
                waiting_action['tool'],
                json.dumps(waiting_action['arguments'])
            )

            waiting_action['result'] = result
            waiting_action['status'] = 'completed'

        except Exception as e:
            waiting_action['status'] = 'failed'
            waiting_action['error'] = str(e)

    else:
        waiting_action['status'] = 'cancelled'

    
    result = execute_plan(
        planned_actions=pending_plan,
        action_executor=action_executor
    )

    pending = any(
        action['status'] == 'waiting_for_confirmation'
        for action in result
    )

    if not pending:
        pending_plan = None

    return result

def get_llm_response(messages):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=[
            CALCULATOR_TOOL, DATETIME_TOOL,
            ADD_TASK_TOOL, LIST_ALL_TASKS_TOOL,
            MARK_TASK_COMPLETE_TOOL, DELETE_TASK_TOOL,
            RESTORE_TASK_TOOL, LIST_DELETED_TASKS_TOOL,
            UPDATE_TASK_TITLE_TOOL, UPDATE_TASK_PRIORITY_TOOL,
            MARK_TASK_NOT_COMPLETE_TOOL
        ],
        tool_choice="auto"
    )

    assistant_message = response.choices[0].message
    return assistant_message

def execute_tool(tool_name, raw_arguments):
    arguments = json.loads(raw_arguments)
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object.")
    function = TOOLS.get(tool_name)
    if function is None:
        raise ValueError(f"The tool {tool_name} doesn't exist")
    signature = inspect.signature(function)
    bound_arguments = signature.bind(**arguments)
    bound_arguments.apply_defaults()

    for name, parameter in signature.parameters.items():
        expected_type = parameter.annotation
        actual_value = bound_arguments.arguments[name]

        if expected_type is float:
            valid = isinstance(actual_value, (int, float)) and not isinstance(actual_value, bool)

        elif expected_type is int:
            valid = isinstance(actual_value, int) and not isinstance(actual_value, bool)

        else:
            valid = isinstance(actual_value, expected_type)

        if not valid:
            raise TypeError(
                f"Type mismatch for '{name}': expected {expected_type}, "
                f"got {type(actual_value)}"
            )
    
    result = function(**arguments)
    return result

def process_tool_calls(tool_calls, messages, attempts):

    global pending_action

    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        
        try:
            arguments = json.loads(tool_call.function.arguments)

            if not isinstance(arguments, dict):
                raise ValueError("Tool arguments must be a JSON object.")
            
            attempt_key = (
                tool_name,
                json.dumps(arguments, sort_keys=True)
            )

            print(f"[DEBUG] Tool requested: {tool_name}")
            print(f"[DEBUG] Raw arguments: {arguments}")

            if attempts.get(attempt_key, 0) >= MAX_RETRIES:
                result = f"Maximum retries exceeded for tool '{tool_name}'. Do not retry this operation."
            else:
                try:
                    if requires_confirmation(tool_name):

                        if tool_name == "delete_task":
                            task = get_task_by_id(arguments['task_id'])

                            if task['deleted']:
                                result = (
                                    f"Task '{task['title']}' (ID: {task['id']}) "
                                    "has already been deleted."
                                )

                            else:
                                pending_action = {
                                    "tool_name": tool_name,
                                    "arguments": arguments,
                                    "tool_call_id": tool_call.id,
                                    "task_title": task['title']
                                }
                                return True                            
                    result = execute_tool(tool_name, json.dumps(arguments))
                    attempts.pop(attempt_key, None)
                except Exception as e:
                    attempts[attempt_key] = attempts.get(attempt_key, 0) + 1
                    result = f"Tool '{tool_name}' execution failed: {e}"
        except Exception as e:
            result = f"Tool '{tool_name}' execution failed: {e}"
        print(f"[DEBUG] Tool result: {result}")
        messages.append({
            'role': 'tool',
            'tool_call_id': tool_call.id,
            'name': tool_name,
            'content': str(result)
        })
    
    return False

def handle_pending_action(user_input, context):
    global pending_action

    tool_name = pending_action["tool_name"]
    arguments = pending_action["arguments"]

    if user_input.strip().lower() == "y":
        try:
            result = execute_tool(tool_name, json.dumps(arguments))
        except Exception as e:
            result = f"Tool execution failed: {e}"

    elif user_input.strip().lower() == "n":
        result = "The user rejected this operation. The action was NOT executed."

    else:
        return "Please answer y or n."

    tool_call_id = pending_action["tool_call_id"]

    pending_action = None

    return tool_name, tool_call_id, result

def run_agent(messages, context, attempts=None):
    if attempts is None:
        attempts = {}

    MAX_TOOL_ROUNDS = 10

    for round_number in range(MAX_TOOL_ROUNDS):
        print(f"\n[DEBUG] Tool round: {round_number + 1}")

        assistant_message = get_llm_response(messages)
        tool_calls = assistant_message.tool_calls

        if not tool_calls:
            answer = assistant_message.content or ""

            messages.append({
                "role": "assistant",
                "content": answer
            })

            context[:] = messages[1:]
            return answer

        messages.append(assistant_message)

        confirmation_required = process_tool_calls(
            tool_calls=tool_calls,
            messages=messages,
            attempts=attempts
        )

        if confirmation_required:
            context[:] = messages[1:]

            action = pending_action

            return (
                f"Are you sure you want to delete "
                f"'{action['task_title']}' (ID: {action['arguments']['task_id']})? "
                "Proceed? (y/n)"
            )

    answer = "I couldn't complete the request within the allowed tool-call limit."

    context[:] = messages[1:]
    context.append({
        "role": "assistant",
        "content": answer
    })

    return answer

def resume_after_confirmation(
        tool_name, tool_call_id, tool_result, context
    ):

    context.append({
        'role': 'tool',
        'tool_call_id': tool_call_id,
        'name': tool_name,
        'content': str(tool_result)
    })

    messages = [SYSTEM_MESSAGE, *context]

    return run_agent(messages=messages, context=context)

def get_response(user_message: str, context=None) -> str:
    if context is None:
        context = []

    messages = [SYSTEM_MESSAGE, *context]

    messages.append({
        "role": "user",
        "content": user_message
    })
    print("[DEBUG] New request.")
    
    return run_agent(messages=messages, context=context)

if __name__ == "__main__":
    context = []
    initialize_database()

    while True:
        user_input = input("\nYou: ")
        user_input = user_input.strip()
        if not user_input:
            continue
        if pending_action is not None:
            confirmation_result = handle_pending_action(user_input, context)

            if isinstance(confirmation_result, tuple):
                tool_name, tool_call_id, result = confirmation_result

                answer = resume_after_confirmation(
                    tool_name,
                    tool_call_id,
                    result,
                    context
                )
            else:
                answer = confirmation_result

            print(f"\nTaskPilot: {answer}")
            continue
        if user_input.lower() in ["exit", "quit"]:
            context = []
            break
        answer = get_response(user_input, context)
        
        print(f"\nTaskPilot: {answer}")