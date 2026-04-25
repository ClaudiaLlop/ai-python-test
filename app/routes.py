from fastapi import APIRouter, status, HTTPException
from models import NotificationCreateResponse, NotificationCreate, NotificationStatusResponse
from service import service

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
    return NotificationStatusResponse(id=record.id, status=record.status)
