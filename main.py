"""Точка входа: загрузка данных из API в БД и демонстрация DBManager."""

import time

import requests

from src.api_clients import NominatimClient, OpenSkyClient
from src.config import COUNTRIES, get_db_params
from src.db_filler import DataLoader
from src.db_manager import DBManager
from src.db_setup import DatabaseInitializer


def load_data(db_params: dict) -> None:
    """Получает данные из API и сохраняет их в БД."""
    nominatim, opensky, loader = NominatimClient(), OpenSkyClient(), DataLoader(db_params)

    for country in COUNTRIES:
        try:
            bbox = nominatim.get_bbox(country)
            time.sleep(1)  # правило Nominatim: не чаще 1 запроса в секунду
            if bbox is None:
                print(f"{country}: не найдена в Nominatim")
                continue
            country_id = loader.save_country(country, bbox)
            states = opensky.get_states(bbox)
            count = loader.save_aeroplanes(states, country_id)
            print(f"{country}: сохранено самолётов — {count}")
        except requests.RequestException as err:
            print(f"{country}: ошибка запроса — {err}")
        time.sleep(2)  # пауза из-за лимитов OpenSky


def main() -> None:
    """Создаёт БД и таблицы, загружает данные и выводит примеры выборок."""
    db_params = get_db_params()
    initializer = DatabaseInitializer(db_params)
    initializer.create_database()
    initializer.create_tables()

    load_data(db_params)

    db = DBManager(db_params)
    print("\nСтраны и количество самолётов:", db.get_countries_and_aeroplanes_count())
    print("Средняя скорость:", db.get_avg_speed())
    print("Самолётов быстрее среднего:", len(db.get_aeroplanes_with_higher_speed()))
    print("Позывные с 'LOT':", db.get_aeroplanes_with_keyword("LOT")[:5])


if __name__ == "__main__":
    main()
