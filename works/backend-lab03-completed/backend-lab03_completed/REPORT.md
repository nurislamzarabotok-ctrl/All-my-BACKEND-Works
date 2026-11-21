# Report

**Name:** Danil
**Group:** PO-25
**Date:** 21.11.2026

## The loc of the broken record

`1.text` (`(1, 'text')`) — вторая запись в `messages.json` (`id: 2`, `author: "Timur"`), где в поле `text` стояло число `5` вместо строки (`Input should be a valid string`).

## The exact error from TODO 3 and TODO 4

```
TypeError: Object of type datetime is not JSON serializable
```

## The way out you chose, and why

Было два варианта: передать `default=str` в `json.dump` или сериализовать через Pydantic `model_dump(mode="json")`.

Я перевёл `Message` на `BaseModel` с полем `created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))` и сохраняю сообщения через `[m.model_dump(mode="json") for m in messages]`. Такой вариант лучше `default=str`, потому что Pydantic сам форматирует `datetime` в стандартный ISO 8601 (совпадающий с форматом ответов FastAPI), корректно читает его обратно через `TypeAdapter(list[Message]).validate_python(...)` и не маскирует ошибки сериализации других типов.

## Sources

Документация Pydantic (`TypeAdapter`, `Field`, `model_dump(mode="json")`) и `pydantic-settings`.
