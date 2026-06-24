"""
reports.py - Export current weather + forecast to TXT or CSV.

Public functions
----------------
export_txt(weather, forecast, alerts, filepath) -> None
export_csv(weather, forecast, filepath)          -> None
"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path


# ── helpers ──────────────────────────────────────────────────────────────────

def _header(weather: dict) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"Weather Report — {weather['city']}, {weather['country']}\n"
        f"Generated: {now}\n"
        + "=" * 55 + "\n"
    )


# ── public API ────────────────────────────────────────────────────────────────

def export_txt(
    weather: dict,
    forecast: list[dict],
    alerts: list[str],
    filepath: str | Path,
) -> None:
    """Write a human-readable TXT report to *filepath*."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with filepath.open("w", encoding="utf-8") as f:
        f.write(_header(weather))

        # Current conditions
        f.write("\nCURRENT CONDITIONS\n")
        f.write("-" * 30 + "\n")
        f.write(f"Condition   : {weather['condition']}\n")
        f.write(f"Temperature : {weather['temp_c']}°C  /  {weather['temp_f']}°F\n")
        f.write(f"Feels Like  : {weather['feelslike_c']}°C  /  {weather['feelslike_f']}°F\n")
        f.write(f"Humidity    : {weather['humidity']}%\n")
        f.write(f"Wind        : {weather['wind_kph']} km/h {weather['wind_dir']}\n")
        f.write(f"Pressure    : {weather['pressure_mb']} mb\n")
        f.write(f"Visibility  : {weather['vis_km']} km\n")
        f.write(f"UV Index    : {weather['uv']}\n")

        # Alerts
        if alerts:
            f.write("\nALERTS\n")
            f.write("-" * 30 + "\n")
            for alert in alerts:
                f.write(f"{alert}\n")

        # Forecast
        if forecast:
            f.write("\n3-DAY FORECAST\n")
            f.write("-" * 30 + "\n")
            for day in forecast:
                f.write(
                    f"{day['date']}  |  "
                    f"High {day['max_temp_c']}°C / Low {day['min_temp_c']}°C  |  "
                    f"{day['condition']}\n"
                )

        f.write("\n" + "=" * 55 + "\n")


def export_csv(
    weather: dict,
    forecast: list[dict],
    filepath: str | Path,
) -> None:
    """Write weather data to a CSV file with two sections."""
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    with filepath.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # ── Current ───────────────────────────────────────────────────────
        writer.writerow(["Section", "Current Weather"])
        writer.writerow(["City", weather["city"]])
        writer.writerow(["Country", weather["country"]])
        writer.writerow(["Local Time", weather["localtime"]])
        writer.writerow(["Condition", weather["condition"]])
        writer.writerow(["Temp (°C)", weather["temp_c"]])
        writer.writerow(["Temp (°F)", weather["temp_f"]])
        writer.writerow(["Feels Like (°C)", weather["feelslike_c"]])
        writer.writerow(["Feels Like (°F)", weather["feelslike_f"]])
        writer.writerow(["Humidity (%)", weather["humidity"]])
        writer.writerow(["Wind (km/h)", weather["wind_kph"]])
        writer.writerow(["Wind Direction", weather["wind_dir"]])
        writer.writerow(["Pressure (mb)", weather["pressure_mb"]])
        writer.writerow(["Visibility (km)", weather["vis_km"]])
        writer.writerow(["UV Index", weather["uv"]])
        writer.writerow([])  # blank spacer

        # ── Forecast ──────────────────────────────────────────────────────
        if forecast:
            writer.writerow(["Section", "3-Day Forecast"])
            writer.writerow([
                "Date", "Condition",
                "Max Temp (°C)", "Min Temp (°C)",
                "Max Temp (°F)", "Min Temp (°F)",
                "Precipitation (mm)", "Avg Humidity (%)", "Max Wind (km/h)",
            ])
            for day in forecast:
                writer.writerow([
                    day["date"],
                    day["condition"],
                    day["max_temp_c"],
                    day["min_temp_c"],
                    day["max_temp_f"],
                    day["min_temp_f"],
                    day["totalprecip_mm"],
                    day["avghumidity"],
                    day["maxwind_kph"],
                ])
