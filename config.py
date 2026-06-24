"""
config.py - Centralized configuration and constants for Weather Assistant.
Loads sensitive values (API key) from a .env file using python-dotenv.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ── API ──────────────────────────────────────────────────────────────────────
API_KEY: str = os.getenv("WEATHER_API_KEY", "")
BASE_URL: str = "http://api.weatherapi.com/v1"

# Endpoints
CURRENT_URL: str = f"{BASE_URL}/current.json"
FORECAST_URL: str = f"{BASE_URL}/forecast.json"
IP_URL: str = f"{BASE_URL}/ip.json"          # auto-detect location

# ── Forecast ─────────────────────────────────────────────────────────────────
FORECAST_DAYS: int = 3

# ── Alert thresholds ─────────────────────────────────────────────────────────
HEAT_THRESHOLD_C: float = 35.0        # °C
RAIN_THRESHOLD_MM: float = 10.0       # mm expected precipitation
HUMIDITY_THRESHOLD: int = 85          # %
WIND_THRESHOLD_KPH: float = 50.0      # km/h

# ── Database ──────────────────────────────────────────────────────────────────
DB_PATH: str = "weather_history.db"

# ── UI ────────────────────────────────────────────────────────────────────────
APP_TITLE: str = "Weather Assistant"
APP_WIDTH: int = 900
APP_HEIGHT: int = 680
DEFAULT_THEME: str = "dark"           # "dark" | "light"
DEFAULT_COLOR: str = "blue"

# ── Unit defaults ─────────────────────────────────────────────────────────────
DEFAULT_UNIT: str = "C"               # "C" = Celsius | "F" = Fahrenheit
