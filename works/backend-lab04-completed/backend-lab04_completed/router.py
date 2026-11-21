"""Таблица маршрутов и поиск обработчика по методу и пути."""

from collections.abc import Callable

import handlers
import tasks
from parsing import percent_decode

ROUTES: dict[tuple[str, str], Callable] = {
    ("GET", "/"): handlers.home,
    ("GET", "/about"): handlers.about,
    ("GET", "/contacts"): handlers.contacts,
    ("GET", "/hello/{name}"): handlers.hello,
    ("GET", "/messages"): handlers.get_messages,
    ("POST", "/messages"): handlers.post_message,
    ("GET", "/tasks"): tasks.list_tasks,
    ("POST", "/tasks"): tasks.create_task,
    ("GET", "/tasks/{task_id}"): tasks.get_task,
    ("PUT", "/tasks/{task_id}"): tasks.replace_task,
    ("PATCH", "/tasks/{task_id}"): tasks.patch_task,
    ("DELETE", "/tasks/{task_id}"): tasks.delete_task,
}


def match(pattern: str, path: str) -> dict[str, str] | None:
    pattern_parts = pattern.strip("/").split("/")

    path_parts = [percent_decode(part) for part in path.strip("/").split("/")]

    if len(pattern_parts) != len(path_parts):
        return None

    params: dict[str, str] = {}

    for expected, actual in zip(pattern_parts, path_parts):
        if expected.startswith("{") and expected.endswith("}"):
            params[expected[1:-1]] = actual
        elif expected != actual:
            return None

    return params


def find_route(method: str, path: str) -> tuple[Callable, dict[str, str]] | None:
    for (route_method, pattern), handler in ROUTES.items():
        if route_method != method:
            continue

        params = match(pattern, path)

        if params is not None:
            return handler, params

    return None


def path_exists(path: str) -> bool:
    """Проверяет, существует ли путь хотя бы для какого-нибудь метода (для отличия 405 от 404)."""
    for _route_method, pattern in ROUTES:
        if match(pattern, path) is not None:
            return True
    return False
