from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import os
from app import database

# Initialize FastAPI app
app = FastAPI(
    title="TodoApp API",
    description="A simple and efficient todo list API",
    version="1.0.0"
)

# CORS configuration - allow all origins in production or specific origin from env
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*")
origins = [allowed_origins] if allowed_origins != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response validation
class TodoCreate(BaseModel):
    item: str = Field(..., min_length=1, max_length=500, description="Todo item text")


class TodoUpdate(BaseModel):
    item: Optional[str] = Field(None, min_length=1, max_length=500, description="Updated todo item text")
    completed: Optional[bool] = Field(None, description="Todo completion status")


class TodoResponse(BaseModel):
    id: int
    item: str
    completed: bool
    created_at: str


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    database.init_db()


# API Routes
@app.get("/", tags=["root"])
async def read_root() -> dict:
    return {
        "message": "Welcome to your todo list API!",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["root"])
async def health_check() -> dict:
    """Health check endpoint for deployment monitoring."""
    return {"status": "healthy"}


@app.get("/todos", tags=["todos"], response_model=dict)
async def get_todos() -> dict:
    """Get all todos."""
    try:
        todos = database.get_all_todos()
        return {"data": todos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch todos: {str(e)}")


@app.get("/todos/{todo_id}", tags=["todos"])
async def get_todo(todo_id: int) -> dict:
    """Get a single todo by ID."""
    todo = database.get_todo_by_id(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"data": todo}


@app.post("/todos", tags=["todos"], status_code=201)
async def create_todo(todo: TodoCreate) -> dict:
    """Create a new todo."""
    try:
        new_todo = database.create_todo(todo.item)
        return {"data": new_todo, "message": "Todo created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create todo: {str(e)}")


@app.put("/todos/{todo_id}", tags=["todos"])
async def update_todo(todo_id: int, todo: TodoUpdate) -> dict:
    """Update a todo's text and/or completion status."""
    try:
        updated_todo = database.update_todo(
            todo_id,
            item=todo.item,
            completed=todo.completed
        )
        if not updated_todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"data": updated_todo, "message": "Todo updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update todo: {str(e)}")


@app.delete("/todos/{todo_id}", tags=["todos"])
async def delete_todo(todo_id: int) -> dict:
    """Delete a todo by ID."""
    try:
        success = database.delete_todo(todo_id)
        if not success:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"message": "Todo deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete todo: {str(e)}")
