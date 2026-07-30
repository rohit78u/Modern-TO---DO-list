# TaskSphere

TaskSphere is a modern, polished to-do application built with FastAPI and a responsive frontend. It helps you manage tasks with features like creating, editing, deleting, searching, filtering, and reordering tasks.

## Features

- Add, edit, and delete tasks
- Mark tasks as completed or pending
- Search tasks by title or description
- Filter by status and priority
- Drag and drop to reorder tasks
- Beautiful modern UI with dark/light theme support
- Progress statistics and completion tracking

## Tech Stack

- Python
- FastAPI
- SQLite
- HTML, CSS, JavaScript
- Tailwind CSS

## Project Structure

- `main.py` - FastAPI backend and API endpoints
- `database.py` - SQLite database operations
- `static/index.html` - Frontend UI
- `todo.db` - SQLite database file

## Requirements

Make sure you have Python installed.

## Installation

1. Open the project folder
2. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install fastapi uvicorn
```

## Run the Application

Start the app with:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Then open your browser and visit:

```text
http://127.0.0.1:8000
```

## Notes

- The application uses a local SQLite database, so your tasks are saved in the `todo.db` file.
- If port `8000` is already in use, try a different port such as `8001`.

## Future Improvements

Possible ideas for future updates:

- User authentication and accounts
- Reminders and notifications
- Calendar and recurring tasks
- Cloud sync
- Better analytics and reports
