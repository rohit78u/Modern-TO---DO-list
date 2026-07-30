import sqlite3
import os
from typing import List, Dict, Any, Optional

DB_PATH = "todo.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema."""
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT NOT NULL DEFAULT 'medium',
                due_date TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                task_order INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

def get_tasks(
    status: Optional[str] = None, 
    search: Optional[str] = None, 
    priority: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieves list of tasks with optional filtering, sorted by task_order and ID."""
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []
    
    if status == "completed":
        query += " AND completed = 1"
    elif status == "pending":
        query += " AND completed = 0"
        
    if search:
        query += " AND (title LIKE ? OR description LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
        
    if priority and priority != "all":
        query += " AND priority = ?"
        params.append(priority)
        
    query += " ORDER BY completed ASC, task_order ASC, id DESC"
    
    with get_db_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

def create_task(
    title: str, 
    description: Optional[str] = None, 
    priority: str = "medium", 
    due_date: Optional[str] = None
) -> Dict[str, Any]:
    """Creates a new task and automatically positions it at the end of the order."""
    with get_db_connection() as conn:
        # Get the maximum order value
        max_order_row = conn.execute("SELECT MAX(task_order) as max_order FROM tasks").fetchone()
        next_order = (max_order_row['max_order'] or 0) + 1 if max_order_row else 1
        
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title, description, priority, due_date, completed, task_order)
            VALUES (?, ?, ?, ?, 0, ?)
            """,
            (title, description, priority, due_date, next_order)
        )
        task_id = cursor.lastrowid
        conn.commit()
        
        # Retrieve and return the created task
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return dict(row)

def update_task(
    task_id: int, 
    title: Optional[str] = None, 
    description: Optional[str] = None, 
    priority: Optional[str] = None, 
    due_date: Optional[str] = None, 
    completed: Optional[int] = None,
    task_order: Optional[int] = None
) -> Optional[Dict[str, Any]]:
    """Updates selected fields of an existing task."""
    fields = []
    params = []
    
    if title is not None:
        fields.append("title = ?")
        params.append(title)
    if description is not None:
        fields.append("description = ?")
        params.append(description)
    if priority is not None:
        fields.append("priority = ?")
        params.append(priority)
    if due_date is not None:
        fields.append("due_date = ?")
        params.append(due_date)
    if completed is not None:
        fields.append("completed = ?")
        params.append(completed)
    if task_order is not None:
        fields.append("task_order = ?")
        params.append(task_order)
        
    if not fields:
        # Nothing to update
        with get_db_connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            return dict(row) if row else None
            
    query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"
    params.append(task_id)
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        if cursor.rowcount == 0:
            return None
        conn.commit()
        
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return dict(row) if row else None

def delete_task(task_id: int) -> bool:
    """Deletes a task by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        return cursor.rowcount > 0

def reorder_tasks(ordered_ids: List[int]) -> bool:
    """Updates the order of tasks based on a list of IDs."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        for idx, task_id in enumerate(ordered_ids):
            cursor.execute(
                "UPDATE tasks SET task_order = ? WHERE id = ?",
                (idx, task_id)
            )
        conn.commit()
        return True

def clear_completed_tasks() -> int:
    """Deletes all completed tasks and returns the count of deleted tasks."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE completed = 1")
        conn.commit()
        return cursor.rowcount

def get_stats() -> Dict[str, Any]:
    """Retrieves statistical metrics of the tasks."""
    with get_db_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1").fetchone()[0]
        pending = total - completed
        
        # Priority breakdowns
        high_total = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'high'").fetchone()[0]
        high_completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'high' AND completed = 1").fetchone()[0]
        
        medium_total = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'medium'").fetchone()[0]
        medium_completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'medium' AND completed = 1").fetchone()[0]
        
        low_total = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'low'").fetchone()[0]
        low_completed = conn.execute("SELECT COUNT(*) FROM tasks WHERE priority = 'low' AND completed = 1").fetchone()[0]
        
        completion_rate = round((completed / total * 100), 1) if total > 0 else 0.0
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": completion_rate,
            "priority_breakdown": {
                "high": {"total": high_total, "completed": high_completed, "pending": high_total - high_completed},
                "medium": {"total": medium_total, "completed": medium_completed, "pending": medium_total - medium_completed},
                "low": {"total": low_total, "completed": low_completed, "pending": low_total - low_completed}
            }
        }
