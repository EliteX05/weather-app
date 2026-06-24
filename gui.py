"""
gui.py - CustomTkinter GUI for Weather Assistant.

Layout
------
  ┌──────────────────────────────────────────────────────────────┐
  │  Header (title + clock)                                      │
  ├──────────────────────────────────────────────────────────────┤
  │  Search bar  [city entry] [🔍] [🎤] [📍]  [°C/°F toggle]   │
  ├──────────────────────────────────────────────────────────────┤
  │  Tab: Weather | Forecast | Alerts | History                  │
  │  ─── main content area ─────────────────────────────────────│
  ├──────────────────────────────────────────────────────────────┤
  │  Status bar                   [Export TXT] [Export CSV]      │
  └──────────────────────────────────────────────────────────────┘
"""

from __future__ import annotations

import threading
import tkinter as tk
from datetime import datetime
from io import BytesIO
from tkinter import filedialog, messagebox
from urllib.request import urlopen

import customtkinter as ctk
from PIL import Image, ImageTk

import config
import database as db
import reports
import voice
import weather_api as api


# ── theme setup ────────────────────────────────────────────────────────────

ctk.set_appearance_mode(config.DEFAULT_THEME)
ctk.set_default_color_theme(config.DEFAULT_COLOR)


# ══════════════════════════════════════════════════════════════════════════════
#  Main Application Window
# ══════════════════════════════════════════════════════════════════════════════

class WeatherApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        # ── window setup ────────────────────────────────────────────────
        self.title(config.APP_TITLE)
        self.geometry(f"{config.APP_WIDTH}x{config.APP_HEIGHT}")
        self.minsize(780, 580)
        self.resizable(True, True)

        # ── state ───────────────────────────────────────────────────────
        self._unit      = tk.StringVar(value=config.DEFAULT_UNIT)  # "C" | "F"
        self._city      = tk.StringVar()
        self._status    = tk.StringVar(value="Ready. Enter a city to get started.")
        self._weather   : dict | None = None
        self._forecast  : list[dict] = []
        self._alerts    : list[str] = []
        self._icon_refs : list = []    # keep image refs alive

        db.init_db()
        self._build_ui()
        self._start_clock()

        # Try to pre-fill with the user's current location
        threading.Thread(target=self._auto_detect_location, daemon=True).start()

    # ── UI construction ──────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_search_bar()
        self._build_tabs()
        self._build_status_bar()

    # header ──────────────────────────────────────────────────────────────────

    def _build_header(self) -> None:
        hdr = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray85", "gray20"))
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            hdr, text="🌤  Weather Assistant",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=12, sticky="w")

        self._clock_label = ctk.CTkLabel(
            hdr, text="", font=ctk.CTkFont(size=13),
        )
        self._clock_label.grid(row=0, column=2, padx=20, pady=12, sticky="e")

        # dark/light mode toggle
        self._theme_btn = ctk.CTkButton(
            hdr, text="☀️ Light", width=90, height=28,
            command=self._toggle_theme,
        )
        self._theme_btn.grid(row=0, column=1, padx=0, pady=12, sticky="e")

    # search bar ──────────────────────────────────────────────────────────────

    def _build_search_bar(self) -> None:
        bar = ctk.CTkFrame(self, corner_radius=0)
        bar.grid(row=1, column=0, sticky="ew", padx=0, pady=(0, 4))
        bar.grid_columnconfigure(0, weight=1)

        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.grid(row=0, column=0, padx=20, pady=12)

        self._entry = ctk.CTkEntry(
            inner, textvariable=self._city,
            placeholder_text="Enter city name…",
            width=320, height=38, font=ctk.CTkFont(size=14),
        )
        self._entry.grid(row=0, column=0, padx=(0, 8))
        self._entry.bind("<Return>", lambda _: self._search())

        ctk.CTkButton(
            inner, text="🔍 Search", width=110, height=38,
            command=self._search,
        ).grid(row=0, column=1, padx=(0, 6))

        ctk.CTkButton(
            inner, text="🎤 Voice", width=90, height=38,
            command=self._voice_input,
        ).grid(row=0, column=2, padx=(0, 6))

        ctk.CTkButton(
            inner, text="📍 Locate", width=90, height=38,
            command=self._locate,
        ).grid(row=0, column=3, padx=(0, 16))

        # unit toggle
        ctk.CTkSegmentedButton(
            inner, values=["°C", "°F"], width=100, height=38,
            command=self._on_unit_change,
            variable=self._unit_seg_var(),
        ).grid(row=0, column=4)

    def _unit_seg_var(self) -> tk.StringVar:
        """Map internal 'C'/'F' to displayed '°C'/'°F'."""
        self._seg_var = tk.StringVar(
            value=f"°{self._unit.get()}"
        )
        return self._seg_var

    # tab view ────────────────────────────────────────────────────────────────

    def _build_tabs(self) -> None:
        self._tabs = ctk.CTkTabview(self)
        self._tabs.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 4))

        for tab in ("🌡 Current", "📅 Forecast", "⚠️ Alerts", "🕓 History"):
            self._tabs.add(tab)

        self._build_current_tab()
        self._build_forecast_tab()
        self._build_alerts_tab()
        self._build_history_tab()

    # ── Current tab ───────────────────────────────────────────────────────────

    def _build_current_tab(self) -> None:
        tab = self._tabs.tab("🌡 Current")
        tab.grid_columnconfigure((0, 1), weight=1)
        tab.grid_rowconfigure(1, weight=1)

        # top: icon + city + condition
        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        top.grid_columnconfigure(1, weight=1)

        self._icon_label = ctk.CTkLabel(top, text="")
        self._icon_label.grid(row=0, column=0, padx=(10, 16), pady=8)

        info = ctk.CTkFrame(top, fg_color="transparent")
        info.grid(row=0, column=1, sticky="w")

        self._city_label     = ctk.CTkLabel(info, text="─", font=ctk.CTkFont(size=20, weight="bold"))
        self._city_label.grid(row=0, column=0, sticky="w")

        self._cond_label     = ctk.CTkLabel(info, text="", font=ctk.CTkFont(size=14))
        self._cond_label.grid(row=1, column=0, sticky="w")

        self._temp_main      = ctk.CTkLabel(info, text="", font=ctk.CTkFont(size=40, weight="bold"))
        self._temp_main.grid(row=2, column=0, sticky="w")

        # grid of metric cards
        cards = ctk.CTkFrame(tab)
        cards.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=8, pady=8)
        cards.grid_columnconfigure((0, 1, 2, 3), weight=1)
        cards.grid_rowconfigure((0, 1), weight=1)

        self._metric_vars: dict[str, tk.StringVar] = {}
        metrics = [
            ("Feels Like",  "feelslike"),
            ("Humidity",    "humidity"),
            ("Wind",        "wind"),
            ("Pressure",    "pressure"),
            ("UV Index",    "uv"),
            ("Visibility",  "visibility"),
            ("Wind Dir.",   "wind_dir"),
            ("Local Time",  "localtime"),
        ]
        for idx, (label, key) in enumerate(metrics):
            row, col = divmod(idx, 4)
            var = tk.StringVar(value="─")
            self._metric_vars[key] = var
            self._make_metric_card(cards, label, var, row, col)

    def _make_metric_card(
        self, parent: ctk.CTkFrame, title: str, var: tk.StringVar, row: int, col: int
    ) -> None:
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        card.grid_rowconfigure(1, weight=1)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card, text=title, font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray70"),
        ).grid(row=0, column=0, pady=(8, 0), padx=8)

        ctk.CTkLabel(
            card, textvariable=var,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=1, column=0, pady=(2, 8), padx=8)

    # ── Forecast tab ──────────────────────────────────────────────────────────

    def _build_forecast_tab(self) -> None:
        tab = self._tabs.tab("📅 Forecast")
        tab.grid_columnconfigure((0, 1, 2), weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self._forecast_cards: list[dict] = []
        for i in range(3):
            card = self._make_forecast_card(tab, col=i)
            self._forecast_cards.append(card)

    def _make_forecast_card(self, parent, col: int) -> dict:
        frame = ctk.CTkFrame(parent, corner_radius=12)
        frame.grid(row=0, column=col, padx=10, pady=20, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1)

        widgets: dict[str, ctk.CTkLabel] = {}
        for key, font_size, weight in [
            ("date",   13, "bold"),
            ("icon",   12, "normal"),
            ("cond",   12, "normal"),
            ("high",   20, "bold"),
            ("low",    13, "normal"),
        ]:
            lbl = ctk.CTkLabel(
                frame, text="─",
                font=ctk.CTkFont(size=font_size, weight=weight),
            )
            lbl.grid(row=len(widgets), column=0, pady=4, padx=12)
            widgets[key] = lbl

        return widgets

    # ── Alerts tab ────────────────────────────────────────────────────────────

    def _build_alerts_tab(self) -> None:
        tab = self._tabs.tab("⚠️ Alerts")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self._alerts_box = ctk.CTkTextbox(tab, font=ctk.CTkFont(size=13))
        self._alerts_box.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self._alerts_box.insert("1.0", "Search for a city to see weather alerts.")
        self._alerts_box.configure(state="disabled")

    # ── History tab ───────────────────────────────────────────────────────────

    def _build_history_tab(self) -> None:
        tab = self._tabs.tab("🕓 History")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self._history_frame = ctk.CTkScrollableFrame(tab)
        self._history_frame.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self._history_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # header row
        for col, text in enumerate(["City", "Temp (°C)", "Condition", "Searched At"]):
            ctk.CTkLabel(
                self._history_frame, text=text,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=col, padx=8, pady=4, sticky="w")

        ctk.CTkButton(
            tab, text="🗑  Clear History", width=150,
            fg_color="red", hover_color="darkred",
            command=self._clear_history,
        ).grid(row=1, column=0, pady=(4, 8))

        self._refresh_history()

    # ── Status bar ───────────────────────────────────────────────────────────

    def _build_status_bar(self) -> None:
        bar = ctk.CTkFrame(self, corner_radius=0, height=40)
        bar.grid(row=3, column=0, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            bar, textvariable=self._status,
            font=ctk.CTkFont(size=12),
            anchor="w",
        ).grid(row=0, column=0, padx=16, sticky="w")

        btn_frame = ctk.CTkFrame(bar, fg_color="transparent")
        btn_frame.grid(row=0, column=1, padx=8)

        ctk.CTkButton(
            btn_frame, text="📄 Export TXT", width=120, height=30,
            command=lambda: self._export("txt"),
        ).grid(row=0, column=0, padx=4, pady=4)

        ctk.CTkButton(
            btn_frame, text="📊 Export CSV", width=120, height=30,
            command=lambda: self._export("csv"),
        ).grid(row=0, column=1, padx=4, pady=4)

    # ── Clock ────────────────────────────────────────────────────────────────

    def _start_clock(self) -> None:
        def tick() -> None:
            self._clock_label.configure(
                text=datetime.now().strftime("  %A, %d %B %Y   %H:%M:%S  ")
            )
            self.after(1000, tick)
        tick()

    # ── Theme toggle ─────────────────────────────────────────────────────────

    def _toggle_theme(self) -> None:
        current = ctk.get_appearance_mode().lower()
        new = "light" if current == "dark" else "dark"
        ctk.set_appearance_mode(new)
        self._theme_btn.configure(
            text="🌙 Dark" if new == "light" else "☀️ Light"
        )

    # ── Unit change ──────────────────────────────────────────────────────────

    def _on_unit_change(self, value: str) -> None:
        self._unit.set(value.replace("°", ""))
        if self._weather:
            self._populate_current(self._weather)
            self._populate_forecast(self._forecast)

    # ── Search ───────────────────────────────────────────────────────────────

    def _search(self) -> None:
        city = self._city.get().strip()
        if not city:
            self._status.set("⚠️  Please enter a city name.")
            return
        self._status.set(f"Fetching weather for {city}…")
        threading.Thread(target=self._fetch, args=(city,), daemon=True).start()

    def _fetch(self, city: str) -> None:
        try:
            weather  = api.get_current_weather(city)
            forecast = api.get_forecast(city)
            alerts   = api.get_alerts(weather, forecast)
        except (ValueError, ConnectionError, TimeoutError,
                PermissionError, EnvironmentError, RuntimeError) as exc:
            self.after(0, lambda: self._status.set(f"❌  {exc}"))
            return
        except Exception as exc:
            self.after(0, lambda: self._status.set(f"❌  Unexpected error: {exc}"))
            return

        # cache
        self._weather  = weather
        self._forecast = forecast
        self._alerts   = alerts

        db.save_search(weather["city"], weather["temp_c"], weather["condition"])

        self.after(0, lambda: self._update_ui(weather, forecast, alerts))

    def _update_ui(
        self,
        weather: dict,
        forecast: list[dict],
        alerts: list[str],
    ) -> None:
        self._populate_current(weather)
        self._populate_forecast(forecast)
        self._populate_alerts(alerts)
        self._refresh_history()
        self._status.set(
            f"✅  Last updated: {datetime.now().strftime('%H:%M:%S')}  |  "
            f"{weather['city']}, {weather['country']}"
        )
        voice.speak(
            f"Current weather in {weather['city']}: "
            f"{weather['temp_c']} degrees Celsius with {weather['condition']}."
        )

    # ── Populate current ─────────────────────────────────────────────────────

    def _populate_current(self, w: dict) -> None:
        unit = self._unit.get()
        t    = w["temp_c"]   if unit == "C" else w["temp_f"]
        fl   = w["feelslike_c"] if unit == "C" else w["feelslike_f"]
        sym  = "°C" if unit == "C" else "°F"

        self._city_label.configure(text=f"{w['city']}, {w['country']}")
        self._cond_label.configure(text=w["condition"])
        self._temp_main.configure(text=f"{t}{sym}")

        self._metric_vars["feelslike"].set(f"{fl}{sym}")
        self._metric_vars["humidity"].set(f"{w['humidity']}%")
        self._metric_vars["wind"].set(
            f"{w['wind_kph'] if unit=='C' else w['wind_mph']} "
            f"{'km/h' if unit=='C' else 'mph'}"
        )
        self._metric_vars["pressure"].set(f"{w['pressure_mb']} mb")
        self._metric_vars["uv"].set(str(w["uv"]))
        self._metric_vars["visibility"].set(f"{w['vis_km']} km")
        self._metric_vars["wind_dir"].set(w["wind_dir"])
        self._metric_vars["localtime"].set(w["localtime"])

        self._load_icon(w["icon_url"])

    def _load_icon(self, url: str) -> None:
        def _fetch_icon() -> None:
            try:
                with urlopen(url) as resp:
                    data = resp.read()
                img = Image.open(BytesIO(data)).resize((72, 72), Image.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self._icon_refs.append(photo)
                self.after(0, lambda: self._icon_label.configure(image=photo, text=""))
            except Exception:
                self.after(0, lambda: self._icon_label.configure(text="🌤", font=ctk.CTkFont(size=48)))
        threading.Thread(target=_fetch_icon, daemon=True).start()

    # ── Populate forecast ────────────────────────────────────────────────────

    def _populate_forecast(self, forecast: list[dict]) -> None:
        unit = self._unit.get()
        sym  = "°C" if unit == "C" else "°F"

        for i, day in enumerate(forecast):
            if i >= len(self._forecast_cards):
                break
            card = self._forecast_cards[i]
            hi   = day["max_temp_c"] if unit == "C" else day["max_temp_f"]
            lo   = day["min_temp_c"] if unit == "C" else day["min_temp_f"]
            card["date"].configure(text=day["date"])
            card["cond"].configure(text=day["condition"])
            card["high"].configure(text=f"↑ {hi}{sym}")
            card["low"].configure(text=f"↓ {lo}{sym}")

    # ── Populate alerts ──────────────────────────────────────────────────────

    def _populate_alerts(self, alerts: list[str]) -> None:
        self._alerts_box.configure(state="normal")
        self._alerts_box.delete("1.0", "end")
        if alerts:
            self._alerts_box.insert("1.0", "\n\n".join(alerts))
        else:
            self._alerts_box.insert("1.0", "✅  No weather alerts for this location.")
        self._alerts_box.configure(state="disabled")

    # ── History ──────────────────────────────────────────────────────────────

    def _refresh_history(self) -> None:
        # clear existing rows (skip header row 0)
        for widget in self._history_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get("row", 0)) > 0:
                widget.destroy()

        rows = db.get_history()
        for r_idx, (_, city, temp_c, cond, ts) in enumerate(rows, start=1):
            for c_idx, text in enumerate([city, f"{temp_c}°C", cond, ts]):
                ctk.CTkLabel(
                    self._history_frame, text=text,
                    font=ctk.CTkFont(size=12),
                ).grid(row=r_idx, column=c_idx, padx=8, pady=2, sticky="w")

    def _clear_history(self) -> None:
        if messagebox.askyesno("Clear History", "Delete all search history?"):
            db.clear_history()
            self._refresh_history()
            self._status.set("History cleared.")

    # ── Voice input ──────────────────────────────────────────────────────────

    def _voice_input(self) -> None:
        self._status.set("🎤  Listening… speak a city name.")

        def _listen() -> None:
            city = voice.listen_for_city()
            if city:
                self.after(0, lambda: self._city.set(city))
                self.after(0, self._search)
            else:
                self.after(0, lambda: self._status.set("❌  Voice input failed — please type instead."))

        threading.Thread(target=_listen, daemon=True).start()

    # ── Auto-detect location ─────────────────────────────────────────────────

    def _auto_detect_location(self) -> None:
        city = api.detect_location()
        self.after(0, lambda: self._city.set(city))

    def _locate(self) -> None:
        self._status.set("📍 Detecting your location…")
        def _do() -> None:
            city = api.detect_location()
            self.after(0, lambda: self._city.set(city))
            self.after(0, self._search)
        threading.Thread(target=_do, daemon=True).start()

    # ── Export ───────────────────────────────────────────────────────────────

    def _export(self, fmt: str) -> None:
        if not self._weather:
            messagebox.showwarning("No Data", "Search for a city first.")
            return

        city = self._weather["city"].replace(" ", "_")
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext  = fmt

        path = filedialog.asksaveasfilename(
            initialfile=f"weather_{city}_{ts}.{ext}",
            defaultextension=f".{ext}",
            filetypes=[(f"{ext.upper()} files", f"*.{ext}"), ("All files", "*.*")],
        )
        if not path:
            return

        try:
            if fmt == "txt":
                reports.export_txt(self._weather, self._forecast, self._alerts, path)
            else:
                reports.export_csv(self._weather, self._forecast, path)
            self._status.set(f"✅  Exported to {path}")
        except Exception as exc:
            messagebox.showerror("Export failed", str(exc))
