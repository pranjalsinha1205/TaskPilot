from tools.registry import TOOLS
from tools.schemas import ALL_TOOLS

TOOL_SCHEMAS = {
    tool['function']['name']: tool['function']['parameters']
    for tool in ALL_TOOLS
}

JSON_TYPE_MAPPING = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "object": dict,
    "array": list,
}

def validate_arguments(tool_name, arguments):
    schema = TOOL_SCHEMAS[tool_name]

    properties = schema['properties']
    required = schema['required']
    additional_properties = schema['additionalProperties']

    unexpected_keys = arguments.keys() - properties.keys()

    if not additional_properties and unexpected_keys:
        raise ValueError(
            f"Unexpected arguments for '{tool_name}': '{unexpected_keys}'"
        )

    missing_keys = set(required) - arguments.keys()

    if missing_keys:
        raise ValueError(
            f"Missing required arguments for '{tool_name}': '{missing_keys}'"
        )

    for key, value in arguments.items():
        expected_type = properties[key]['type']
        python_type = JSON_TYPE_MAPPING[expected_type]

        if isinstance(value, bool) and expected_type != "boolean":
            raise TypeError(
                f"Argument '{key}' cannot be a boolean for type '{expected_type}'."
            )

        if not isinstance(value, python_type):
            raise TypeError(
                f"Argument '{key}' has invalid type. "
                f"Expected {expected_type}, got {type(value).__name__}."
            )

        allowed_values = properties[key].get('enum')

        if allowed_values is not None and value not in allowed_values:
            raise ValueError(
                f"Argument '{key}' must be one of '{allowed_values}'. "
                f"Received: '{value}'."
            )

        minimum = properties[key].get('minimum')
        maximum = properties[key].get('maximum')

        if minimum is not None and value < minimum:
            raise ValueError(
                f"Argument '{key}' cannot be less than {minimum}."
            )

        if maximum is not None and value > maximum:
            raise ValueError(
                f"Argument '{key}' cannot be greater than {maximum}."
            )

def validate_plan(plan):
    # 1. Validate the outer structure
    if not isinstance(plan, dict):
        raise TypeError(
            "Malformed output! The plan is supposed to be a dictionary."
        )

    if 'actions' not in plan:
        raise KeyError(
            "There are no 'actions' in this plan."
        )

    actions = plan['actions']

    if not isinstance(actions, list):
        raise TypeError("Actions need to be a list of actions!")

    if len(actions) == 0:
        raise ValueError("Actions cannot be empty.")

    # 2. Validate individual actions
    for action in actions:
        if not isinstance(action, dict):
            raise TypeError(
                "Malformed action objects! Dictionary required."
            )

        required_fields = ('tool', 'arguments', 'depends_on')

        for field in required_fields:
            if field not in action:
                raise KeyError(
                    f"Key '{field}' missing in action!"
                )

        # 3. Validate field types
        if not isinstance(action['tool'], str) or not action['tool'].strip():
            raise TypeError(
                "Tool name must be a non-empty string."
            )

        if not isinstance(action['arguments'], dict):
            raise TypeError(
                "Action arguments must be a dictionary."
            )

        if not isinstance(action['depends_on'], list):
            raise TypeError(
                "Action dependencies must be a list."
            )

        tool_name = action['tool']

        if tool_name not in TOOLS:
            raise ValueError(
                f"Action references unknown tool '{tool_name}'."
            )

        validate_arguments(tool_name, action['arguments'])

        # 4. Validate dependency IDs
        for dependency in action['depends_on']:
            if not isinstance(dependency, str):
                raise TypeError(
                    "Dependency IDs must be strings."
                )

    return actions
