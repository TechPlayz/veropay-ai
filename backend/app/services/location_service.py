from dataclasses import dataclass
from math import isfinite

import requests

from app.config import request_settings

ORS_BASE = "https://api.openrouteservice.org"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

_WMO_TO_WEATHER = {
    0: "Sunny", 1: "Sunny",
    51: "Rain", 53: "Rain", 55: "Rain", 56: "Rain", 57: "Rain",
    61: "Rain", 63: "Rain", 65: "Rain", 66: "Rain", 67: "Rain",
    80: "Rain", 81: "Rain", 82: "Rain",
    95: "Storm", 96: "Storm", 99: "Storm",
}


class LocationServiceError(Exception):
    pass


class LocationUnavailableError(LocationServiceError):
    pass


@dataclass(frozen=True)
class RouteResult:
    distance_km: float
    duration_minutes: int
    weather: str | None


def _geocode(place: str, headers: dict, timeout: int) -> tuple[float, float]:
    response = requests.get(
        f"{ORS_BASE}/geocode/search", headers=headers, params={"text": place, "size": 1},
        timeout=timeout, allow_redirects=False,
    )
    if response.status_code != 200:
        raise LocationServiceError
    lon, lat = map(float, response.json()["features"][0]["geometry"]["coordinates"])
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        raise LocationServiceError
    return lon, lat


def _live_weather(lat: float, lon: float, timeout: int) -> str | None:
    try:
        response = requests.get(
            WEATHER_URL, timeout=timeout, allow_redirects=False,
            params={"latitude": round(lat, 2), "longitude": round(lon, 2),
                    "current": "weather_code,temperature_2m"},
        )
        if response.status_code != 200:
            return None
        current = response.json()["current"]
        code = current["weather_code"]
        temperature = current.get("temperature_2m")
        if code in (0, 1):
            if temperature is None or not isfinite(temperature):
                return None
            return "Extreme Heat" if temperature >= 40 else "Sunny"
        return _WMO_TO_WEATHER.get(code)
    except (requests.RequestException, KeyError, ValueError, TypeError, OverflowError):
        return None


def get_route_info(pickup: str, dropoff: str) -> RouteResult:
    settings = request_settings.get()
    if not settings.ors_key:
        raise LocationUnavailableError
    timeout = settings.provider_timeout
    headers = {"Authorization": settings.ors_key}
    try:
        origin = _geocode(pickup, headers, timeout)
        destination = _geocode(dropoff, headers, timeout)
        response = requests.post(
            f"{ORS_BASE}/v2/directions/driving-car/json",
            headers=headers, json={"coordinates": [origin, destination]},
            timeout=timeout, allow_redirects=False,
        )
        if response.status_code != 200:
            raise LocationServiceError
        summary = response.json()["routes"][0]["summary"]
        distance = float(summary["distance"])
        duration = float(summary["duration"])
        if not (isfinite(distance) and isfinite(duration) and distance > 0 and duration > 0):
            raise LocationServiceError
    except (requests.RequestException, KeyError, IndexError, ValueError, TypeError, OverflowError):
        raise LocationServiceError from None
    weather = _live_weather(origin[1], origin[0], timeout) if settings.weather_enabled else None
    return RouteResult(round(distance / 1000, 2), max(1, round(duration / 60)), weather)
