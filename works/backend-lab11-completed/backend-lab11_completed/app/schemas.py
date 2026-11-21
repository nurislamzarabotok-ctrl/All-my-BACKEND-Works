from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class UserIn(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=32)]


class UserOut(BaseModel):
    id: int
    name: str


class RoomIn(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=50)]

    @field_validator("title")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title cannot be only spaces")
        return v.strip()


class RoomOut(BaseModel):
    id: int
    title: str
