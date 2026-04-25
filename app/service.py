import logging
import uuid

from entities import NotificationRecord, Status
from ai_client import extract_notification
from provider import send_notification

logger = logging.getLogger(__name__)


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

    async def process(self, id: str) -> None:
        record = self._data.get(id)
        if not record:
            return

        record.status = Status.PROCESSING
        try:
            extracted = await extract_notification(record.user_input)
            record.to = extracted["to"]
            record.message = extracted["message"]
            record.type = extracted["type"]

            response = await send_notification(
                to=record.to,
                message=record.message,
                type=record.type
            )

            if response.status_code == 200:
                record.status = Status.SENT
                logger.info(f"Notification {id} sent successfully")
            else:
                record.status = Status.FAILED
                logger.warning(f"Notification {id} failed with status {response.status_code}")
                
        except Exception as e:
            record.status = Status.FAILED
            logger.warning(f"Notification {id} failed with exception {e}")


service = NotificationService()
