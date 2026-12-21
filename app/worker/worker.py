from app.database.connection import get_db_connection
import json
from app.redis_client import redis_client

def update_job_status(job_id: int, status: str):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE jobs
                SET status = %s
                WHERE id = %s;
                """,
                (status, job_id),
            )

def main():
    print("Worker started. Waiting for jobs...")

    while True:
        job = redis_client.blpop("jobs")

        job_data = json.loads(job[1])

        job_id = job_data["id"]

        try:
            update_job_status(job_id, "processing")

            print(f"Received job: {job_data}")
            print(f"Job ID: {job_id}")
            print("Status: processing")
            print(f"Task: {job_data['task']}")
            print(f"Recipient: {job_data['recipient']}")

            update_job_status(job_id, "completed")
            print("Status: completed")

        except Exception as error:
            update_job_status(job_id, "failed")
            print(f"Job failed: {error}")

if __name__ == "__main__":
    main()