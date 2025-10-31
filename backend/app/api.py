from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
import os
from app import database
from app.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user_id
)
from datetime import timedelta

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
class UserRegister(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=8, max_length=72, description="User password")


class UserLogin(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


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


# Authentication Routes
@app.post("/auth/register", tags=["auth"], status_code=201, response_model=TokenResponse)
async def register_user(user: UserRegister) -> TokenResponse:
    """Register a new user."""
    try:
        # Check if user already exists
        existing_user = database.get_user_by_email(user.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        existing_username = database.get_user_by_username(user.username)
        if existing_username:
            raise HTTPException(status_code=400, detail="Username already taken")

        # Hash password and create user
        hashed_password = get_password_hash(user.password)
        new_user = database.create_user(user.email, user.username, hashed_password)

        if not new_user:
            raise HTTPException(status_code=500, detail="Failed to create user")

        # Create access token (sub must be string per JWT spec)
        access_token = create_access_token(data={"sub": str(new_user["id"])})

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**new_user)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")


@app.post("/auth/login", tags=["auth"], response_model=TokenResponse)
async def login_user(user: UserLogin) -> TokenResponse:
    """Login a user and return an access token."""
    try:
        # Get user by email
        db_user = database.get_user_by_email(user.email)
        if not db_user:
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password"
            )

        # Verify password
        if not verify_password(user.password, db_user["hashed_password"]):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password"
            )

        # Create access token (sub must be string per JWT spec)
        access_token = create_access_token(data={"sub": str(db_user["id"])})

        # Remove hashed_password from response
        user_data = {k: v for k, v in db_user.items() if k != "hashed_password"}

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**user_data)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login failed: {str(e)}")


@app.get("/auth/me", tags=["auth"], response_model=UserResponse)
async def get_current_user(user_id: int = Depends(get_current_user_id)) -> UserResponse:
    """Get current authenticated user information."""
    user = database.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user)


@app.get("/todos", tags=["todos"], response_model=dict)
async def get_todos(user_id: int = Depends(get_current_user_id)) -> dict:
    """Get all todos for the authenticated user."""
    try:
        todos = database.get_all_todos(user_id)
        return {"data": todos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch todos: {str(e)}")


@app.get("/todos/{todo_id}", tags=["todos"])
async def get_todo(todo_id: int, user_id: int = Depends(get_current_user_id)) -> dict:
    """Get a single todo by ID for the authenticated user."""
    todo = database.get_todo_by_id(todo_id, user_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"data": todo}


@app.post("/todos", tags=["todos"], status_code=201)
async def create_todo(todo: TodoCreate, user_id: int = Depends(get_current_user_id)) -> dict:
    """Create a new todo for the authenticated user."""
    try:
        new_todo = database.create_todo(todo.item, user_id)
        return {"data": new_todo, "message": "Todo created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create todo: {str(e)}")


@app.put("/todos/{todo_id}", tags=["todos"])
async def update_todo(todo_id: int, todo: TodoUpdate, user_id: int = Depends(get_current_user_id)) -> dict:
    """Update a todo's text and/or completion status for the authenticated user."""
    try:
        updated_todo = database.update_todo(
            todo_id,
            user_id,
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
async def delete_todo(todo_id: int, user_id: int = Depends(get_current_user_id)) -> dict:
    """Delete a todo by ID for the authenticated user."""
    try:
        success = database.delete_todo(todo_id, user_id)
        if not success:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"message": "Todo deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete todo: {str(e)}")
