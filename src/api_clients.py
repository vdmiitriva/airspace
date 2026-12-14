"""Клиенты для работы с внешними API: Nominatim и OpenSky."""

import requests


class NominatimClient:
    """Получает географические границы страны через Nominatim."""

    URL = "https://nominatim.openstreetmap.org/search"
    HEADERS = {"User-Agent": "opensky-coursework/1.0"}  # без User-Agent Nominatim отклонит запрос

    def get_bbox(self, country: str) -> dict | None:
        """Возвращает bounding box страны или None, если страна не найдена.

        :param country: название страны.
        :return: словарь с ключами lat_min, lat_max, lon_min, lon_max.
        """
        response = requests.get(
            self.URL,
            params={"q": country, "format": "json", "limit": 1},
            headers=self.HEADERS,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        if not data:
            return None
        south, north, west, east = map(float, data[0]["boundingbox"])
        return {"lat_min": south, "lat_max": north, "lon_min": west, "lon_max": east}


class OpenSkyClient:
    """Получает самолёты, находящиеся в заданной области, через OpenSky."""

    URL = "https://opensky-network.org/api/states/all"

    def get_states(self, bbox: dict) -> list:
        """Возвращает список векторов состояния самолётов в области.

        :param bbox: словарь с ключами lat_min, lat_max, lon_min, lon_max.
        :return: список состояний (пустой список, если самолётов нет).
        """
        response = requests.get(
            self.URL,
            params={
                "lamin": bbox["lat_min"],
                "lamax": bbox["lat_max"],
                "lomin": bbox["lon_min"],
                "lomax": bbox["lon_max"],
            },
            timeout=20,
        )
        response.raise_for_status()
        return response.json().get("states") or []
