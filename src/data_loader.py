from typing import List, Dict, Any
import os
from dotenv import load_dotenv
import psycopg2
from hh_api import HHApi

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 5432))
DB_NAME = os.getenv("DB_NAME", "hh_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

COMPANIES = [
    "Yandex",
    "Sber",
    "Tinkoff",
    "VK",
    "Mail.ru Group",
    "Ozon",
    "JetBrains",
    "Gazprom",
    "Rambler",
    "Kaspersky"
]


class DataLoader:
    def __init__(self):
        self.api = HHApi()
        self.conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )

    def _insert_company(self, info: Dict[str, Any]) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO companies (hh_id, name, url, area)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (hh_id) DO UPDATE SET name=EXCLUDED.name
            RETURNING id
            """,
            (
                info.get("id"),
                info.get("name"),
                info.get("alternate_url"),
                info.get("area", {}).get("name") if info.get("area") else None,
            ),
        )
        company_id = cur.fetchone()[0]
        self.conn.commit()
        cur.close()
        return company_id

    def _insert_vacancy(self, company_id: int, vac: Dict[str, Any]) -> None:
        cur = self.conn.cursor()
        salary = vac.get("salary") or {}
        cur.execute(
            """
            INSERT INTO vacancies
            (hh_id, company_id, title, description,
             salary_from, salary_to, salary_currency,
             salary_gross, area, url, published_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (hh_id) DO NOTHING
            """,
            (
                vac.get("id"),
                company_id,
                vac.get("name"),
                vac.get("snippet", {}).get("responsibility") or "",
                salary.get("from"),
                salary.get("to"),
                salary.get("currency"),
                salary.get("gross"),
                vac.get("area", {}).get("name"),
                vac.get("alternate_url"),
                vac.get("published_at"),
            ),
        )
        self.conn.commit()
        cur.close()

    def load(self, companies: List[str] = None) -> None:
        companies = companies or COMPANIES
        for name in companies:
            print(f"Поиск работодателя: {name}")
            items = self.api.search_employers(name, per_page=5)
            if not items:
                print(f"  -> Не найдено результатов для {name}")
                continue
            emp = items[0]
            hh_id = emp.get("id")
            info = self.api.get_employer(hh_id)
            company_id = self._insert_company(info)
            print(f"  -> Компания ID в БД: {company_id}")
            vacancies = self.api.get_vacancies_for_employer(info.get("id"))
            for vac in vacancies:
                self._insert_vacancy(company_id, vac)
            print(f"  -> Загружено вакансий: {len(vacancies)}")

    def close(self):
        self.conn.close()
