"""Конфигурация проекта: параметры БД и список отслеживаемых стран."""

import os

from dotenv import load_dotenv

load_dotenv()

COUNTRIES = [
    "Poland",
    "Germany",
    "Hungary",
    "Italy",
    "Spain",
    "Switzerland",
    "Austria",
    "Czechia",
    "Slovakia",
    "Belgium",
]


def get_db_params(dbname: str | None = None) -> dict:
    """Возвращает параметры подключения к PostgreSQL из переменных окружения.

    :param dbname: имя БД; если не указано, берётся DB_NAME из .env.
    """
    return {
        "dbname": dbname or os.getenv("DB_NAME", "opensky_db"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", ""),
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
    }
