from pydantic import BaseModel
from datetime import datetime
from typing import Dict, Any, Optional

class TaskBase(BaseModel):
    task_type: str
    params: Dict[str, Any] = {}

class TaskCreate(TaskBase):
    pass

class TaskOut(BaseModel):
    id: int
    task_type: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
