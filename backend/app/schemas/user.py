"""User profile schemas."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict, EmailStr


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str | None = None
    city: str | None = None
    state: str | None = None
    role: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    city: str | None = None
    state: str | None = None
