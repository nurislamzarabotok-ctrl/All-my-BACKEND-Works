"""Обработчики маршрутов. Каждая функция возвращает готовый HTML."""

import html

MESSAGES: list[str] = []


def home() -> str:
    return "<h1>Homepage</h1>"


def about(query: dict[str, list[str]]) -> str:
    return f"<h1>About</h1></br><p>Query: {query}</p>"


def hello(name: str) -> str:
    return f"<h1>Hello, {html.escape(name)}!</h1>"


def contacts() -> str:
    return "<h1>Contacts</h1>"


def post_message(body: str) -> str:
    MESSAGES.append(body)
    return "<h1>Saved</h1>"


def get_messages() -> str:
    items = "".join(f"<li>{html.escape(m)}</li>" for m in MESSAGES)
    return f"<h1>Messages</h1><ul>{items}</ul>"
