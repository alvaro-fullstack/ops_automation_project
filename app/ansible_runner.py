import subprocess
import json
import logging
from sqlalchemy.orm import Session
from app.models import Task
import os

logger = logging.getLogger(__name__)

ANSIBLE_DIR = os.getenv("ANSIBLE_DIR", "ansible")

def run_playbook(task_id: int, task_type: str, params: dict, db: Session):
    try:
        # Mark as RUNNING
        db_task = db.query(Task).filter(Task.id == task_id).first()
        if not db_task:
            logger.error(f"Task {task_id} not found")
            return
            
        db_task.status = "RUNNING"
        db.commit()

        # The playbook name directly maps to the task_type (e.g., create_user -> create_user.yml)
        playbook_path = os.path.join(ANSIBLE_DIR, "playbooks", f"{task_type}.yml")
        inventory_path = os.path.join(ANSIBLE_DIR, "inventory.ini")
        
        if not os.path.exists(playbook_path):
            raise FileNotFoundError(f"Playbook {playbook_path} not found for task type: {task_type}")

        # Assemble Ansible command
        cmd = [
            "ansible-playbook",
            "-i", inventory_path,
            playbook_path,
            "--extra-vars", json.dumps(params)
        ]

        logger.info(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)

        logger.info(f"Ansible stdout: {result.stdout}")
        
        if result.returncode == 0:
            db_task.status = "COMPLETED"
        else:
            logger.error(f"Ansible error stdout: {result.stdout}")
            logger.error(f"Ansible error stderr: {result.stderr}")
            db_task.status = "FAILED"
            
    except Exception as e:
        logger.error(f"Failed to execute task {task_id}: {str(e)}")
        if db_task:
            db_task.status = "FAILED"
    finally:
        if db_task:
            db.commit()
