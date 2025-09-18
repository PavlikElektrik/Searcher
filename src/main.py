from db_init import create_database_if_not_exists, create_tables
from data_loader import DataLoader
from ui import interactive


def main():
    # Создаем БД и таблицы
    create_database_if_not_exists()
    create_tables()

    # Загружаем данные
    loader = DataLoader()
    loader.load()
    loader.close()

    # Запускаем интерфейс
    interactive()


if __name__ == "__main__":
    main()
