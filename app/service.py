import uuid

from entities import NotificationRecord


class NotificationService:
    def __init__(self):
        self._data: dict[str, NotificationRecord] = {}

    async def create(self, user_input: str) -> NotificationRecord:
        record = NotificationRecord(
            id=str(uuid.uuid4()),
            user_input=user_input
        )
        self._data[record.id] = record
        return record

    async def get(self, id: str) -> NotificationRecord | None:
        return self._data.get(id)


service = NotificationService()
