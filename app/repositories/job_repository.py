from app.database.connection import get_db_connection


def create_job(task: str, recipient: str):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (task, recipient, status)
                VALUES (%s, %s, %s)
                RETURNING id, task, recipient, status, created_at;
                """,
                (task, recipient, "pending"),
            )

            job = cur.fetchone()

    return job

def get_job_by_id(job_id: int):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, task, recipient, status, created_at
                FROM jobs
                WHERE id = %s;
                """,
                (job_id,),
            )

            job = cur.fetchone()

    return job