"""Повторная отправка приветствия и получение статуса задачи Celery."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from celery_app import celery_app, queue_welcome
from dependencies import get_current_user
from models import User
from schemas import TaskStatus

router = APIRouter(prefix="/tasks", tags=["Уведомления"])


@router.post("/welcome", response_model=TaskStatus, status_code=202)
def request_welcome(user: User = Depends(get_current_user)):
    task_id = queue_welcome(user.id)
    if task_id is None:
        raise HTTPException(503, "Очередь недоступна. Попробуйте позже.")
    return {"task_id": task_id, "status": "PENDING", "result": None}


@router.get("/{task_id}", response_model=TaskStatus)
def get_task_status(task_id: UUID, user: User = Depends(get_current_user)):
    result = celery_app.AsyncResult(str(task_id))
    return {"task_id": str(task_id), "status": result.status,
            "result": "Готово" if result.successful() else None}
