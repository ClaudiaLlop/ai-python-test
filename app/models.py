from typing import Literal

from pydantic import BaseModel


class NotificationCreate(BaseModel):
    user_input: str


class NotificationCreateResponse(BaseModel):
    id: str


class NotificationStatusResponse(BaseModel):
    id: str
    status: Literal["queued", "processing", "sent", "failed"]
