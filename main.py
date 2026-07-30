import os
from typing import Optional, List
from fastapi import FastAPI, HTTPException, status, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

import database

app = FastAPI(
    title="Premium To-Do App",
    description="A highly modern, interactive task manager with drag-and-drop and real-time stats.",
    version="1.0.0"
)

# Initialize the database
database.init_db()

# --- Pydantic Schemas for Request Validation ---

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Detailed task description")
    priority: str = Field("medium", description="Priority level: low, medium, high")
    due_date: Optional[str] = Field(None, description="ISO Date string (YYYY-MM-DD)")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[str] = Field(None)
    due_date: Optional[str] = Field(None)
    completed: Optional[int] = Field(None, ge=0, le=1)
    task_order: Optional[int] = Field(None)

class ReorderPayload(BaseModel):
    ids: List[int] = Field(..., description="Ordered list of task IDs")

# --- Endpoints ---

@app.get("/", response_class=HTMLResponse)
def get_frontend():
    """Serves the interactive frontend HTML."""
    static_file_path = os.path.join("static", "index.html")
    if not os.path.exists(static_file_path):
        raise HTTPException(
            status_code=404, 
            detail="Frontend file not found. Ensure static/index.html is created."
        )
    with open(static_file_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/api/tasks")
def read_tasks(
    status: Optional[str] = Query(None, description="Filter by status: completed, pending"),
    search: Optional[str] = Query(None, description="Search term for title or description"),
    priority: Optional[str] = Query(None, description="Filter by priority: low, medium, high")
):
    """Retrieves all tasks matching the specified filters."""
    try:
        return database.get_tasks(status=status, search=search, priority=priority)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks", status_code=status.HTTP_201_CREATED)
def add_task(payload: TaskCreate):
    """Creates a new task."""
    p_val = payload.priority.lower()
    if p_val not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Priority must be 'low', 'medium', or 'high'")
    try:
        return database.create_task(
            title=payload.title.strip(),
            description=payload.description.strip() if payload.description else None,
            priority=p_val,
            due_date=payload.due_date if payload.due_date else None
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/tasks/{task_id}")
def edit_task(task_id: int, payload: TaskUpdate):
    """Updates fields of an existing task."""
    if payload.priority is not None:
        p_val = payload.priority.lower()
        if p_val not in ["low", "medium", "high"]:
            raise HTTPException(status_code=400, detail="Priority must be 'low', 'medium', or 'high'")
        payload.priority = p_val
        
    try:
        task = database.update_task(
            task_id=task_id,
            title=payload.title.strip() if payload.title is not None else None,
            description=payload.description.strip() if payload.description is not None else None,
            priority=payload.priority,
            due_date=payload.due_date if payload.due_date is not None else None,
            completed=payload.completed,
            task_order=payload.task_order
        )
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return task
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/tasks/{task_id}")
def remove_task(task_id: int):
    """Deletes a task."""
    try:
        success = database.delete_task(task_id)
        if not success:
            raise HTTPException(status_code=404, detail="Task not found")
        return {"detail": "Task deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks/reorder")
def reorder(payload: ReorderPayload):
    """Reorders tasks according to the sequence of IDs provided."""
    try:
        database.reorder_tasks(payload.ids)
        return {"detail": "Tasks reordered successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks/clear-completed")
def clear_completed():
    """Deletes all completed tasks."""
    try:
        count = database.clear_completed_tasks()
        return {"detail": f"Cleared {count} completed tasks", "count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
def fetch_stats():
    """Returns analytics about tasks."""
    try:
        return database.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
