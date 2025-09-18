from typing import List, Dict, Any, Optional
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "hh_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")


class DBManager:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )

    def _dict_cursor(self):
        return self.conn.cursor(cursor_factory=RealDictCursor)

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        cur = self._dict_cursor()
        cur.execute(
            """
            SELECT c.name AS company, COUNT(v.id) AS vacancies_count
            FROM companies c
            LEFT JOIN vacancies v ON v.company_id = c.id
            GROUP BY c.name
            ORDER BY vacancies_count DESC;
            """
        )
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        cur = self._dict_cursor()
        cur.execute(
            """
            SELECT c.name AS company, v.title, v.salary_from, v.salary_to, v.salary_currency, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.id
            ORDER BY c.name;
            """
        )
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]

    def get_avg_salary(self) -> Optional[float]:
        cur = self._dict_cursor()
        cur.execute(
            """
            SELECT AVG(
                CASE
                    WHEN v.salary_from IS NOT NULL AND v.salary_to IS NOT NULL
                        THEN (v.salary_from + v.salary_to)/2
                    ELSE COALESCE(v.salary_from, v.salary_to)
                END
            ) AS avg_salary
            FROM vacancies v
            WHERE v.salary_from IS NOT NULL OR v.salary_to IS NOT NULL;
            """
        )
        row = cur.fetchone()
        cur.close()
        return float(row["avg_salary"]) if row and row["avg_salary"] is not None else None

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        cur = self._dict_cursor()
        cur.execute(
            """
            WITH vacancy_avg AS (
                SELECT v.id, v.title, c.name AS company,
                CASE
                    WHEN v.salary_from IS NOT NULL AND v.salary_to IS NOT NULL
                        THEN (v.salary_from + v.salary_to)/2
                    ELSE COALESCE(v.salary_from, v.salary_to)
                END AS vac_salary
                FROM vacancies v
                JOIN companies c ON v.company_id = c.id
            ), overall AS (
                SELECT AVG(vac_salary) AS avg_salary
                FROM vacancy_avg WHERE vac_salary IS NOT NULL
            )
            SELECT id, company, title, vac_salary
            FROM vacancy_avg, overall
            WHERE vac_salary IS NOT NULL AND vac_salary > overall.avg_salary
            ORDER BY vac_salary DESC;
            """
        )
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        cur = self._dict_cursor()
        pattern = f"%{keyword}%"
        cur.execute(
            """
            SELECT c.name AS company, v.title, v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.id
            WHERE v.title ILIKE %s
            ORDER BY c.name;
            """,
            (pattern,)
        )
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]

    def close(self):
        self.conn.close()
