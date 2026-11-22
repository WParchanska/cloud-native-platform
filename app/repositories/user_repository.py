from app.database.connection import get_db_connection


def get_all_users():
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, email FROM users ORDER BY id;"
            )
            rows = cur.fetchall()

    return rows

def create_user(username: str, email: str):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO users (username, email)
                VALUES (%s, %s)
                RETURNING id, username, email;
                """,
                (username, email),
            )
            new_user = cur.fetchone()

    return new_user

def update_user(user_id: int, username: str, email: str):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE users
                SET username = %s, email = %s
                WHERE id = %s
                RETURNING id, username, email;
                """,
                (username, email, user_id),
            )
            updated_user = cur.fetchone()

    return updated_user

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

    return deleted_user