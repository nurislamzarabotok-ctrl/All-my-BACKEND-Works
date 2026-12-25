from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserIn(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"name": "aida", "password": "kilc-2026-pass", "display_name": "Aida"}]},
    )

    name: Annotated[str, Field(min_length=2, max_length=32)]
    password: Annotated[str, Field(min_length=8, max_length=128)]
    display_name: str | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    display_name: str
    role: str
    bio: str | None = None
    avatar_url: str | None = None


class ProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: Annotated[str, Field(min_length=1, max_length=64)] | None = None
    bio: Annotated[str, Field(max_length=200)] | None = None


class PasswordIn(BaseModel):
    old_password: str
    new_password: Annotated[str, Field(min_length=8, max_length=128)]


class RoleIn(BaseModel):
    role: Literal["user", "admin"]


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


class RefreshIn(BaseModel):
    refresh_token: str


class LotIn(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"title": "Old bike", "start_price": 5000}]})

    title: Annotated[str, Field(min_length=1, max_length=100)]
    start_price: Annotated[int, Field(gt=0)]

    @field_validator("title")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title cannot be only spaces")
        return v.strip()


class LotPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    start_price: Annotated[int, Field(gt=0)] | None = None

    @field_validator("title", "start_price")
    @classmethod
    def not_null(cls, v):
        if v is None:
            raise ValueError("may be left out, but not null")
        return v


class LotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    start_price: int
    owner: str


class BidIn(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"amount": 6000}]})

    amount: Annotated[int, Field(gt=0)]


class BidOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    lot_id: int
    amount: int
    author: str


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
