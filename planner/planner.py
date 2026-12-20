import os
import json

from dotenv import load_dotenv
from groq import Groq

from tools.schemas import ALL_TOOLS

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model = os.getenv("GROQ_MODEL")

client = Groq(api_key=api_key)

PLANNER_SYSTEM_MESSAGE = """
You are TaskPilot's planning component.

Your responsibility is to convert user requests into
structured execution plans.

You must:
1. Identify the actions required to fulfil the request.
2. Select tools from the available tool list.
3. Provide valid arguments for each tool.
4. Identify dependencies between actions.
5. Assign a unique ID to every action.
6. Set every action's initial status to pending.

Rules:
- Do not execute any tools.
- Do not invent tool names or arguments.
- Independent actions must not depend on each other.
- An action must depend on another action only when
  the latter must complete first.

Tool argument constraints:
- add_task:
  - title must be a non-empty string.
  - priority must be an integer between 1 and 5.
  - If the user doesn't specify priority, use 3.
- update_task_priority:
  - priority must be an integer between 1 and 5.
- mark_task_complete:
  - task_id must be an integer.
- mark_task_not_complete:
  - task_id must be an integer.
- delete_task:
  - task_id must be an integer.
- restore_task:
  - task_id must be an integer.
- Return only the structured execution plan.
"""

def generate_plan(user_request, context=None):
    if context is None:
        context = []

    system_message = {
        "role": "system",
        "content": (
            PLANNER_SYSTEM_MESSAGE
            + "\nAvailable tools:\n"
            + json.dumps(ALL_TOOLS, indent=2)
            + """

            Return a JSON object in this exact structure:
            {
                "actions": [
                    {
                        "id": "A1",
                        "tool": "tool_name",
                        "arguments": {},
                        "depends_on": [],
                        "status": "pending"
                    }
                ]
            }
            """
        )
    }

    messages = [
        system_message,
        *context,
        {
            "role": "user",
            "content": user_request
        }
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)