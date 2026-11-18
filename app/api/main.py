import os
from fastapi import FastAPI, HTTPException
import psycopg
from pydantic import BaseModel, EmailStr


# Database configuration
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


def get_db_connection():
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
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

@app.get("/config-check")
def config_check():
    return {
        "db_host": DB_HOST,
        "db_port": DB_PORT,
        "db_name": DB_NAME,
        "db_user": DB_USER,
        "db_password_configured": bool(DB_PASSWORD),
    }

@app.get("/users")
def get_users():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, email FROM users ORDER BY id;"
            )
            rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "username": row[1],
            "email": row[2],
        }
        for row in rows
    ]

@app.post("/users")
def create_user(user: UserCreate):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (username, email)
                VALUES (%s, %s)
                RETURNING id, username, email;
                """,
                (user.username, user.email),
            )
            new_user = cur.fetchone()

    return {
        "id": new_user[0],
        "username": new_user[1],
        "email": new_user[2],
    }

@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserUpdate):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE users
                SET username = %s, email = %s
                WHERE id = %s
                RETURNING id, username, email;
                """,
                (user.username, user.email, user_id),
            )
            updated_user = cur.fetchone()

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
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM users
                WHERE id = %s
                RETURNING id;
                """,
                (user_id,),
            )
            deleted_user = cur.fetchone()

    if deleted_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return {
        "message": "User deleted successfully",
        "id": deleted_user[0],
    }