class ActionRequiresConfirmation(Exception):
    pass

def all_dependencies_complete(
        action: dict, planned_actions: list[dict]
    ):
    dependencies = action['depends_on']
    if len(dependencies) == 0:
        return True
    dependency_status = [
        i['status']
        for i in planned_actions
        if i['id'] in dependencies
    ]

    return all(
        status == 'completed'
        for status in dependency_status
    )

def planner(planned_actions: list[dict]):
    executable_actions = []

    for action in planned_actions:
        if action['status'] != 'pending':
            continue
        if all_dependencies_complete(action, planned_actions):
            executable_actions.append(action)

    return executable_actions

def execute_plan(planned_actions, action_executor):
    while True:

        mark_blocked_actions(planned_actions)

        executable_actions = planner(planned_actions)

        if not executable_actions:
            break

        for action in executable_actions:
            try:
                action['result'] = action_executor(action)
                action['status'] = 'completed'

            except ActionRequiresConfirmation:
                action['status'] = 'waiting_for_confirmation'
                return planned_actions

            except Exception as e:
                action['status'] = 'failed'
                action['error'] = str(e)

    return planned_actions

def dependencies_blocked(
        action: dict, planned_actions: list[dict]
    ):
    dependencies = action['depends_on']
    if len(dependencies) == 0:
        return False
    dependency_status = [
        i['status']
        for i in planned_actions
        if i['id'] in dependencies
    ]

    return any(
        status in ('failed', 'blocked', 'cancelled')
        for status in dependency_status
    )

def mark_blocked_actions(planned_actions):
    while True:
        dependencies_failure = [
            i for i in planned_actions
            if i['status'] == 'pending' and
            dependencies_blocked(i, planned_actions)
        ]

        if not dependencies_failure:
            break

        for action in dependencies_failure:
            action['status'] = 'blocked'

    return planned_actions

def has_unique_ids(planned_actions: list[dict]):
    ids = [action['id'] for action in planned_actions]
    return len(ids) == len(set(ids))

def dependencies_exist(planned_actions: list[dict]):
    dependencies = [] 
    # not using list comprehension because the depends_on can be more than 1.
    for action in planned_actions:
        dependencies += action['depends_on']

    dependencies = set(dependencies)

    ids = [action['id'] for action in planned_actions]
    ids = set(ids)

    for dependency in dependencies:
        if dependency not in ids:
            return False
    return True

def self_dependency(planned_actions):
    invalid_actions = [
        action for action in planned_actions
        if action['id'] in action['depends_on']
    ]
    return bool(invalid_actions)

def get_dependencies(action_id, planned_actions):
    action = next(
        action for action in planned_actions
        if action['id'] == action_id
    )
    return action['depends_on']

def dfs(action_id, visited, recursion_stack, planned_actions):
    if action_id in recursion_stack:
        return True

    if action_id in visited:
        return False

    visited.add(action_id)
    recursion_stack.add(action_id)

    dependencies = get_dependencies(action_id, planned_actions)

    for dependency in dependencies:
        if dfs(dependency, visited, recursion_stack, planned_actions):
            return True

    recursion_stack.remove(action_id)
    return False

def has_cycle(planned_actions):
    visited = set()
    recursion_stack = set()

    for action in planned_actions:
        action_id = action['id']
        if action_id not in visited:
            if dfs(action_id, visited, recursion_stack, planned_actions):
                return True

    return False

def validate_execution_graph(planned_actions: list[dict]):
    if not has_unique_ids(planned_actions):
        raise ValueError("Duplicate action IDs.")

    if not dependencies_exist(planned_actions):
        raise ValueError("A dependency does not exist.")

    if self_dependency(planned_actions):
        raise ValueError("An action cannot depend on itself.")

    if has_cycle(planned_actions):
        raise ValueError("Circular dependency exist.")

    return True
