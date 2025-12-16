from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.db.database import get_db
from app.db.models import Task

router = APIRouter()


class TaskCreate(BaseModel):
    topic: str
    task_number: int
    exam_type: str
    content: str
    image_url: Optional[str] = None
    correct_answer: str


class TaskUpdate(BaseModel):
    topic: Optional[str] = None
    task_number: Optional[int] = None
    exam_type: Optional[str] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    correct_answer: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    topic: str
    task_number: int
    exam_type: str
    content: str
    image_url: Optional[str] = None
    correct_answer: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[TaskResponse])
def get_tasks(
    skip: int = 0,
    limit: int = 100,
    topic: Optional[str] = None,
    exam_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Task)
    if topic:
        query = query.filter(Task.topic == topic)
    if exam_type:
        query = query.filter(Task.exam_type == exam_type)
    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/", response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}


@router.get("/topics/list", response_model=List[str])
def get_topics(exam_type: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Task.topic).distinct()
    if exam_type:
        query = query.filter(Task.exam_type == exam_type)
    topics = [topic[0] for topic in query.all()]
    return sorted(topics)

