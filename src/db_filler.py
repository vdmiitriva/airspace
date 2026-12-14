"""Заполнение таблиц данными, полученными из API."""

import psycopg2


class DataLoader:
    """Сохраняет страны и самолёты в БД."""

    def __init__(self, db_params: dict):
        """:param db_params: параметры подключения к БД."""
        self.db_params = db_params

    def save_country(self, name: str, bbox: dict) -> int:
        """Сохраняет страну (или обновляет границы) и возвращает её country_id.

        :param name: название страны.
        :param bbox: границы страны.
        """
        conn = psycopg2.connect(**self.db_params)
        try:
            with conn, conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO countries (name, lat_min, lat_max, lon_min, lon_max)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (name) DO UPDATE SET
                        lat_min = EXCLUDED.lat_min, lat_max = EXCLUDED.lat_max,
                        lon_min = EXCLUDED.lon_min, lon_max = EXCLUDED.lon_max
                    RETURNING country_id
                    """,
                    (name, bbox["lat_min"], bbox["lat_max"], bbox["lon_min"], bbox["lon_max"]),
                )
                return cur.fetchone()[0]
        finally:
            conn.close()

    def save_aeroplanes(self, states: list, country_id: int) -> int:
        """Сохраняет самолёты воздушного пространства страны.

        Индексы вектора состояния OpenSky: 0 icao24, 1 callsign, 2 origin_country,
        5 longitude, 6 latitude, 7 baro_altitude, 8 on_ground, 9 velocity.

        :param states: список состояний из OpenSky.
        :param country_id: идентификатор страны в таблице countries.
        :return: количество обработанных самолётов.
        """
        rows = []
        for s in states:
            callsign = (s[1] or "").strip() or None
            rows.append((s[0], callsign, s[2], s[5], s[6], s[7], s[9], s[8], country_id))

        conn = psycopg2.connect(**self.db_params)
        try:
            with conn, conn.cursor() as cur:
                cur.executemany(
                    """
                    INSERT INTO aeroplanes (icao24, callsign, origin_country, longitude,
                        latitude, altitude, velocity, on_ground, country_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (icao24) DO UPDATE SET
                        callsign = EXCLUDED.callsign, longitude = EXCLUDED.longitude,
                        latitude = EXCLUDED.latitude, altitude = EXCLUDED.altitude,
                        velocity = EXCLUDED.velocity, on_ground = EXCLUDED.on_ground,
                        country_id = EXCLUDED.country_id
                    """,
                    rows,
                )
        finally:
            conn.close()
        return len(rows)
