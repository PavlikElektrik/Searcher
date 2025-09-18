from typing import Dict, Any, List
import requests

BASE = "https://api.hh.ru"


class HHApi:
    USER_AGENT = "hh_searcher/1.0"

    def __init__(self, timeout: int = 10):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.USER_AGENT})
        self.timeout = timeout

    def search_employers(self, text: str, per_page: int = 20) -> List[Dict[str, Any]]:
        params = {"text": text, "per_page": per_page}
        resp = self.session.get(f"{BASE}/employers", params=params, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json().get("items", [])

    def get_employer(self, employer_id: int) -> Dict[str, Any]:
        resp = self.session.get(f"{BASE}/employers/{employer_id}", timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def get_vacancies_for_employer(self, employer_id: int, per_page: int = 100) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        page = 0
        while True:
            params = {"employer_id": employer_id, "per_page": per_page, "page": page}
            resp = self.session.get(f"{BASE}/vacancies", params=params, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            results.extend(data.get("items", []))
            if page >= data.get("pages", 0) - 1:
                break
            page += 1
        return results
