from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import logging

from app import models, schemas
from app.database import engine, get_db
from app.ansible_runner import run_playbook

# Create database models
models.Base.metadata.create_all(bind=engine)

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Ops Automation API", 
    description="API to trigger infrastructure changes via Ansible for enterprise automation",
    version="1.0.0"
)

@app.post("/tasks", response_model=schemas.TaskOut, status_code=202)
def create_task(task_in: schemas.TaskCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Creates a new infrastructure automation task. 
    It runs the necessary Ansible playbook in the background.
    """
    db_task = models.Task(task_type=task_in.task_type)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    # Submit to FastAPI BackgroundTasks to avoid blocking the HTTP response
    background_tasks.add_task(run_playbook, db_task.id, db_task.task_type, task_in.params, db)

    return db_task

@app.get("/tasks", response_model=list[schemas.TaskOut])
def get_tasks(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieves the list of all automation tasks and their current execution status.
    """
    tasks = db.query(models.Task).offset(skip).limit(limit).all()
    return tasks

@app.get("/tasks/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """
    Retrieves a specific task by its ID.
    """
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
