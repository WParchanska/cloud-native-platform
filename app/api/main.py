import psycopg
from app.database.connection import get_db_connection
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from app.repositories.user_repository import (
    get_all_users,
    create_user,
    update_user as update_user_record,
    delete_user as delete_user_record,
)

class UserCreate(BaseModel):
    username: str
    email: EmailStr

class UserUpdate(BaseModel):
    username: str
    email: EmailStr

app = FastAPI(
    title="Cloud Native Platform API",
    description="API for our cloud-native infrastructure platform",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "message": "Cloud Native Platform is running!",
        "status": "healthy",
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/live")
def liveness_check():
    return {"status": "alive"}


@app.get("/health/ready")
def readiness_check():
    try:
        conn = get_db_connection()
        conn.close()

        return {"status": "ready"}

    except (psycopg.Error, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable",
        )

@app.get("/config-check")
def config_check():
    return {
        "message": "Database configuration is managed by the database module."
    }

@app.get("/users")
def get_users():
    rows = get_all_users()

    return [
        {
            "id": row[0],
            "username": row[1],
            "email": row[2],
        }
        for row in rows
    ]

@app.post("/users")
def create_user_endpoint(user: UserCreate):
    new_user = create_user(user.username, user.email)

    return {
        "id": new_user[0],
        "username": new_user[1],
        "email": new_user[2],
    }

@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    updated_user = update_user_record(
        user_id,
        user.username,
        user.email,
    )

    if updated_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return {
        "id": updated_user[0],
        "username": updated_user[1],
        "email": updated_user[2],
    }

@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    deleted_user = delete_user_record(user_id)

    if deleted_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return {
        "message": "User deleted successfully",
        "id": deleted_user[0],
    }