"""Создание базы данных и таблиц в PostgreSQL."""

import psycopg2

from src.config import get_db_params


class DatabaseInitializer:
    """Отвечает только за создание БД и структуры таблиц."""

    def __init__(self, db_params: dict):
        """:param db_params: параметры подключения к целевой БД."""
        self.db_params = db_params

    def create_database(self) -> None:
        """Создаёт БД, если она ещё не существует."""
        name = self.db_params["dbname"]
        conn = psycopg2.connect(**get_db_params("postgres"))
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
                if not cur.fetchone():
                    cur.execute(f'CREATE DATABASE "{name}"')
        finally:
            conn.close()

    def create_tables(self) -> None:
        """Создаёт таблицы countries и aeroplanes."""
        with psycopg2.connect(**self.db_params) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS countries (
                        country_id SERIAL PRIMARY KEY,
                        name       VARCHAR(100) UNIQUE NOT NULL,
                        lat_min    REAL,
                        lat_max    REAL,
                        lon_min    REAL,
                        lon_max    REAL
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS aeroplanes (
                        icao24         VARCHAR(10) PRIMARY KEY,
                        callsign       VARCHAR(20),
                        origin_country VARCHAR(100),
                        longitude      REAL,
                        latitude       REAL,
                        altitude       REAL,
                        velocity       REAL,
                        on_ground      BOOLEAN,
                        country_id     INTEGER REFERENCES countries(country_id)
                    )
                """)
        # контекстный менеджер psycopg2 делает commit, соединение закроем явно
        conn.close()
