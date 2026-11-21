"""The /tasks resource: a JSON API written by hand, with no framework.

Every handler here returns a pair (status, data). server.py turns data into
JSON and sends it with that status. Return (204, None) for an empty body.
"""

import json
from dataclasses import asdict, dataclass


@dataclass
class Task:
    id: int
    title: str
    done: bool = False


TASKS: list[Task] = []
next_id = 1

ALLOWED_FIELDS = {"title", "done"}


def check_new(data) -> str | None:
    """The rules for a whole task (POST and PUT). Returns what is wrong, or None."""
    if not isinstance(data, dict):
        return "body must be a JSON object"
    if "title" not in data:
        return "title is required"
    if not isinstance(data["title"], str) or not data["title"].strip():
        return "title must be a non-empty string"
    if len(data["title"].strip()) > 100:
        return "title must be at most 100 characters"
    if not isinstance(data.get("done", False), bool):
        return "done must be true or false"
    return None


def check_patch(data) -> str | None:
    """Проверка полей для частичного обновления задачи (PATCH)."""
    if not isinstance(data, dict):
        return "body must be a JSON object"
    unknown = set(data) - ALLOWED_FIELDS
    if unknown:
        return f"unknown field(s): {', '.join(sorted(unknown))}"
    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return "title must be a non-empty string"
        if len(data["title"].strip()) > 100:
            return "title must be at most 100 characters"
    if "done" in data:
        if not isinstance(data["done"], bool):
            return "done must be true or false"
    return None


def find(task_id: int) -> Task | None:
    for task in TASKS:
        if task.id == task_id:
            return task
    return None


def not_found(task_id: int) -> tuple[int, dict]:
    return 404, {"detail": f"Task {task_id} not found", "code": "task_not_found"}


def list_tasks() -> tuple[int, list]:
    return 200, [asdict(task) for task in TASKS]


def create_task(body: str) -> tuple[int, dict]:
    global next_id

    data = json.loads(body)  # broken JSON raises ValueError, and the server answers 400
    error = check_new(data)
    if error:
        return 422, {"detail": error}

    task = Task(id=next_id, title=data["title"].strip(), done=data.get("done", False))
    TASKS.append(task)
    next_id += 1
    return 201, asdict(task)


def get_task(task_id: str) -> tuple[int, dict]:
    tid = int(task_id)
    task = find(tid)
    if task is None:
        return not_found(tid)
    return 200, asdict(task)


def delete_task(task_id: str) -> tuple[int, dict | None]:
    tid = int(task_id)
    task = find(tid)
    if task is None:
        return not_found(tid)
    TASKS.remove(task)
    return 204, None


def replace_task(task_id: str, body: str) -> tuple[int, dict]:
    tid = int(task_id)
    task = find(tid)
    if task is None:
        return not_found(tid)

    data = json.loads(body)
    error = check_new(data)
    if error:
        return 422, {"detail": error}

    task.title = data["title"].strip()
    task.done = data.get("done", False)
    return 200, asdict(task)


def patch_task(task_id: str, body: str) -> tuple[int, dict]:
    tid = int(task_id)
    task = find(tid)
    if task is None:
        return not_found(tid)

    data = json.loads(body)
    error = check_patch(data)
    if error:
        return 422, {"detail": error}

    # Меняем только те поля, которые реально пришли в теле запроса
    if "title" in data:
        task.title = data["title"].strip()
    if "done" in data:
        task.done = data["done"]
    return 200, asdict(task)
