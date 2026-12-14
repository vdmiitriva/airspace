"""Класс DBManager для выборок из БД."""

import psycopg2

AEROPLANE_COLUMNS = (
    "a.icao24, a.callsign, a.origin_country, a.longitude, a.latitude, "
    "a.altitude, a.velocity, a.on_ground, c.name AS airspace_country"
)


class DBManager:
    """Подключается к PostgreSQL и возвращает данные о странах и самолётах."""

    def __init__(self, db_params: dict):
        """:param db_params: параметры подключения к БД."""
        self.db_params = db_params

    def _query(self, sql: str, args: tuple | None = None) -> list:
        """Выполняет SELECT-запрос и возвращает все строки."""
        conn = psycopg2.connect(**self.db_params)
        try:
            with conn.cursor() as cur:
                cur.execute(sql, args)
                return cur.fetchall()
        finally:
            conn.close()

    def get_countries_and_aeroplanes_count(self) -> list:
        """Возвращает список (страна, количество самолётов в её воздушном пространстве)."""
        return self._query("""
            SELECT c.name, COUNT(a.icao24)
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.country_id
            GROUP BY c.name
            ORDER BY COUNT(a.icao24) DESC
        """)

    def get_all_aeroplanes(self) -> list:
        """Возвращает список всех воздушных судов."""
        return self._query(f"""
            SELECT {AEROPLANE_COLUMNS}
            FROM aeroplanes a
            LEFT JOIN countries c ON c.country_id = a.country_id
        """)

    def get_avg_speed(self) -> float | None:
        """Возвращает среднюю скорость самолётов (м/с)."""
        return self._query("SELECT AVG(velocity) FROM aeroplanes")[0][0]

    def get_aeroplanes_with_higher_speed(self) -> list:
        """Возвращает самолёты, скорость которых выше средней."""
        return self._query(f"""
            SELECT {AEROPLANE_COLUMNS}
            FROM aeroplanes a
            LEFT JOIN countries c ON c.country_id = a.country_id
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes)
        """)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list:
        """Возвращает самолёты, в позывном которых есть переданные символы.

        :param keyword: подстрока позывного, например 'ACA' (Air Canada).
        """
        return self._query(
            f"""
            SELECT {AEROPLANE_COLUMNS}
            FROM aeroplanes a
            LEFT JOIN countries c ON c.country_id = a.country_id
            WHERE a.callsign ILIKE %s
        """,
            (f"%{keyword}%",),
        )
