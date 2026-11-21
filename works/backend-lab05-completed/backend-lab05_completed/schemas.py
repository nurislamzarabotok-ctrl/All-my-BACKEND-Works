"""What the client may send: TaskIn and TaskPatch, Pydantic models."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskIn(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=100)]
    done: bool = False

    @field_validator("title")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be blank")
        return v.strip()


class TaskPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    done: bool | None = None

    # Сначала проверяем на null, и только потом делаем strip, иначе None.strip() упадёт
    @field_validator("title", "done")
    @classmethod
    def not_null(cls, v):
        if v is None:
            raise ValueError("may be left out, but not null")
        return v

    @field_validator("title")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title must not be blank")
        return v.strip()
