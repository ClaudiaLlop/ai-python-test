from dataclasses import dataclass
from enum import StrEnum


class Status(StrEnum):
    QUEUED = "queued"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"


@dataclass
class NotificationRecord:
    id: str
    user_input: str
    to: str | None = None
    message: str | None = None
    type: str | None = None
    status: Status = Status.QUEUED
