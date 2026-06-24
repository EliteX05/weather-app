"""
weather_api.py - Handles all communication with WeatherAPI.com.

Public functions
----------------
get_current_weather(city)  -> dict
get_forecast(city, days)   -> list[dict]
get_alerts(weather_data)   -> list[str]
detect_location()          -> str   (city from caller's IP)
"""

from __future__ import annotations

import requests

import config


# ── helpers ──────────────────────────────────────────────────────────────────

def _check_api_key() -> None:
    if not config.API_KEY:
        raise EnvironmentError(
            "WEATHER_API_KEY is not set. "
            "Add it to your .env file and restart the app."
        )


def _get(url: str, params: dict) -> dict:
    """
    Perform a GET request and return parsed JSON.
    Raises descriptive exceptions for every foreseeable failure.
    """
    _check_api_key()
    try:
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            "No internet connection. "
            "Please check your network and try again."
        )
    except requests.exceptions.Timeout:
        raise TimeoutError(
            "The weather server took too long to respond. "
            "Try again in a moment."
        )

    if response.status_code == 400:
        raise ValueError("City not found. Please check the spelling and try again.")
    if response.status_code == 401:
        raise PermissionError("Invalid API key. Check your WEATHER_API_KEY in .env.")
    if response.status_code == 403:
        raise PermissionError("API key has been disabled or exceeded quota.")
    if not response.ok:
        raise RuntimeError(
            f"WeatherAPI returned an unexpected error "
            f"(HTTP {response.status_code})."
        )

    return response.json()


# ── public API ────────────────────────────────────────────────────────────────

def get_current_weather(city: str) -> dict:
    """
    Return a flat dict of current weather fields for *city*.

    Raises
    ------
    ValueError       city name not recognised
    ConnectionError  no network
    TimeoutError     server too slow
    EnvironmentError API key missing
    """
    if not city.strip():
        raise ValueError("Please enter a city name.")

    raw = _get(
        config.CURRENT_URL,
        {"key": config.API_KEY, "q": city, "aqi": "no"},
    )

    loc = raw["location"]
    cur = raw["current"]

    return {
        "city":           loc["name"],
        "country":        loc["country"],
        "region":         loc["region"],
        "localtime":      loc["localtime"],
        "temp_c":         cur["temp_c"],
        "temp_f":         cur["temp_f"],
        "feelslike_c":    cur["feelslike_c"],
        "feelslike_f":    cur["feelslike_f"],
        "humidity":       cur["humidity"],
        "wind_kph":       cur["wind_kph"],
        "wind_mph":       cur["wind_mph"],
        "wind_dir":       cur["wind_dir"],
        "pressure_mb":    cur["pressure_mb"],
        "vis_km":         cur["vis_km"],
        "uv":             cur["uv"],
        "condition":      cur["condition"]["text"],
        "condition_code": cur["condition"]["code"],
        "icon_url":       "https:" + cur["condition"]["icon"],
    }


def get_forecast(city: str, days: int = config.FORECAST_DAYS) -> list[dict]:
    """
    Return a list of daily forecast dicts (up to *days* entries).
    Each dict also carries the raw `day` sub-dict for alert analysis.
    """
    if not city.strip():
        raise ValueError("Please enter a city name.")

    raw = _get(
        config.FORECAST_URL,
        {"key": config.API_KEY, "q": city, "days": days, "aqi": "no", "alerts": "no"},
    )

    forecasts: list[dict] = []
    for day_raw in raw["forecast"]["forecastday"]:
        d = day_raw["day"]
        forecasts.append({
            "date":          day_raw["date"],
            "max_temp_c":    d["maxtemp_c"],
            "min_temp_c":    d["mintemp_c"],
            "max_temp_f":    d["maxtemp_f"],
            "min_temp_f":    d["mintemp_f"],
            "avg_temp_c":    d["avgtemp_c"],
            "avg_temp_f":    d["avgtemp_f"],
            "condition":     d["condition"]["text"],
            "icon_url":      "https:" + d["condition"]["icon"],
            "totalprecip_mm": d["totalprecip_mm"],
            "avghumidity":   d["avghumidity"],
            "maxwind_kph":   d["maxwind_kph"],
            "_raw_day":      d,                  # kept for alert checks
        })

    return forecasts


def get_alerts(weather: dict, forecast: list[dict]) -> list[str]:
    """
    Analyse current + forecast data and return a list of human-readable
    alert strings.  Empty list means no alerts.
    """
    alerts: list[str] = []

    # Heatwave
    if weather["temp_c"] >= config.HEAT_THRESHOLD_C:
        alerts.append(
            f"🌡️  Heatwave Alert: Temperature is {weather['temp_c']}°C "
            f"— stay hydrated and avoid prolonged sun exposure."
        )

    # High humidity
    if weather["humidity"] >= config.HUMIDITY_THRESHOLD:
        alerts.append(
            f"💧 High Humidity Alert: Humidity is {weather['humidity']}% "
            f"— it may feel uncomfortable outside."
        )

    # Strong wind
    if weather["wind_kph"] >= config.WIND_THRESHOLD_KPH:
        alerts.append(
            f"💨 Strong Wind Alert: Wind speed is {weather['wind_kph']} km/h "
            f"— be careful outdoors."
        )

    # Heavy rain (from forecast today)
    if forecast:
        today = forecast[0]
        if today["totalprecip_mm"] >= config.RAIN_THRESHOLD_MM:
            alerts.append(
                f"🌧️  Heavy Rain Alert: {today['totalprecip_mm']} mm of rain "
                f"is expected today — carry an umbrella."
            )

    return alerts


def detect_location() -> str:
    """
    Best-effort: return the city name inferred from the caller's public IP.
    Falls back to 'London' if detection fails.
    """
    _check_api_key()
    try:
        raw = _get(config.IP_URL, {"key": config.API_KEY, "q": "auto:ip"})
        return raw.get("city", "London")
    except Exception:
        return "London"
