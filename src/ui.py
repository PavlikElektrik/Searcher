from db_manager import DBManager


def print_companies_counts(db: DBManager):
    for r in db.get_companies_and_vacancies_count():
        print(f" - {r['company']}: {r['vacancies_count']}")


def print_all_vacancies(db: DBManager):
    for r in db.get_all_vacancies():
        sal = f"{r['salary_from']} - {r['salary_to']} {r['salary_currency']}" if r['salary_from'] or r['salary_to'] else "не указана"
        print(f" - [{r['company']}] {r['title']} | {sal} | {r['url']}")


def print_avg_salary(db: DBManager):
    avg = db.get_avg_salary()
    print(f"Средняя зарплата: {avg:.2f}" if avg else "Нет данных.")


def print_higher_than_avg(db: DBManager):
    for r in db.get_vacancies_with_higher_salary():
        print(f" - {r['company']}: {r['title']} | {r['vac_salary']}")


def print_vacancies_with_keyword(db: DBManager, keyword: str):
    for r in db.get_vacancies_with_keyword(keyword):
        sal = f"{r['salary_from']} - {r['salary_to']}" if r['salary_from'] or r['salary_to'] else "не указана"
        print(f" - [{r['company']}] {r['title']} | {sal} | {r['url']}")


def interactive():
    db = DBManager()
    try:
        while True:
            print("\nМеню:")
            print("1. Компании и количество вакансий")
            print("2. Все вакансии")
            print("3. Средняя зарплата")
            print("4. Вакансии с зарплатой выше средней")
            print("5. Вакансии по ключевому слову")
            print("0. Выход")

            choice = input("Выберите пункт: ").strip()

            if choice == "1":
                print_companies_counts(db)
            elif choice == "2":
                print_all_vacancies(db)
            elif choice == "3":
                print_avg_salary(db)
            elif choice == "4":
                print_higher_than_avg(db)
            elif choice == "5":
                keyword = input("Введите ключевое слово: ").strip()
                print_vacancies_with_keyword(db, keyword)
            elif choice == "0":
                break
            else:
                print("Неверный выбор!")
    finally:
        db.close()
