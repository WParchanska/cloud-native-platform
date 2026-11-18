import os
import psycopg
import pytest
from dotenv import load_dotenv

load_dotenv()

os.environ["DB_HOST"] = os.getenv("DB_HOST", "localhost")
os.environ["DB_PORT"] = os.getenv("DB_PORT", "5433")
os.environ["DB_NAME"] = os.getenv("DB_NAME", os.getenv("TEST_POSTGRES_DB", "platform_test_db"))
os.environ["DB_USER"] = os.getenv("DB_USER", os.getenv("TEST_POSTGRES_USER", "test_user"))
os.environ["DB_PASSWORD"] = os.getenv("DB_PASSWORD", os.getenv("TEST_POSTGRES_PASSWORD", "test_password"))


@pytest.fixture(autouse=True)
def clean_test_database():
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE users RESTART IDENTITY;")

    yield

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE users RESTART IDENTITY;")


def pytest_configure():
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(100) NOT NULL,
                    email VARCHAR(255) NOT NULL
                );
            """)