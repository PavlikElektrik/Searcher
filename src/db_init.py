import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "hh_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


def create_database_if_not_exists(target_db: str = None) -> None:
    target_db = target_db or DB_NAME
    conn = psycopg2.connect(
        dbname="postgres",
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (target_db,))
    if not cur.fetchone():
        cur.execute(f"CREATE DATABASE {target_db}")
    cur.close()
    conn.close()


def create_tables() -> None:
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS companies (
            id SERIAL PRIMARY KEY,
            hh_id INTEGER UNIQUE,
            name TEXT NOT NULL,
            url TEXT,
            area TEXT
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS vacancies (
            id SERIAL PRIMARY KEY,
            hh_id TEXT UNIQUE,
            company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
            title TEXT,
            description TEXT,
            salary_from NUMERIC,
            salary_to NUMERIC,
            salary_currency TEXT,
            salary_gross BOOLEAN,
            area TEXT,
            url TEXT,
            published_at TIMESTAMP
        );
        """
    )

    conn.commit()
    cur.close()
