from fastapi import APIRouter, status, HTTPException, BackgroundTasks
from models import NotificationCreateResponse, NotificationCreate, NotificationStatusResponse
from service import service
from entities import Status

router = APIRouter(prefix="/v1")


@router.post("/requests", response_model=NotificationCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_request(payload: NotificationCreate):
    record = await service.create(user_input=payload.user_input)
    return NotificationCreateResponse(id=record.id)


@router.get("/requests/{id}", response_model=NotificationStatusResponse)
async def get_request(id: str):
    record = await service.get(id)
    if not record:
        raise HTTPException(status_code=404, detail="Request not found")
    return NotificationStatusResponse(id=record.id, status=record.status.value)


@router.post("/requests/{id}/process", response_model=None, status_code=status.HTTP_202_ACCEPTED)
async def process_request(id: str, background_tasks: BackgroundTasks):
    record = await service.get(id)
    if not record:
        raise HTTPException(status_code=404, detail="Request not found")
    if record.status != Status.QUEUED:
        raise HTTPException(status_code=409, detail="Request already processed")
    background_tasks.add_task(service.process, id)
    return None
