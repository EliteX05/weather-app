# 🌤 Weather Assistant

A full-featured desktop weather application built with Python, showcasing
end-to-end software engineering skills including API integration, GUI
development, database management, file handling, and speech I/O.

---

## ✨ Features

| Category | What it does |
|---|---|
| **Current weather** | Temperature, Feels Like, Humidity, Wind, Pressure, UV Index, Visibility |
| **3-day forecast** | Daily high/low, condition, precipitation, humidity |
| **Smart alerts** | Heatwave · Heavy rain · High humidity · Strong wind |
| **Voice input** | Speak a city name via microphone (Google Speech API) |
| **Voice output** | Reads weather summary aloud (pyttsx3 / Windows SAPI) |
| **Modern GUI** | Dark/Light mode, weather icons, live clock, unit toggle |
| **Auto-locate** | Detects your city from public IP on launch |
| **SQLite history** | Saves every search; viewable & clearable in-app |
| **Export** | Save reports as `.txt` or `.csv` |

---

## 🗂 Project Structure

```
weather_assistant/
│
├── main.py          # Entry point — just runs the GUI
├── gui.py           # CustomTkinter UI (tabs, widgets, event handlers)
├── weather_api.py   # WeatherAPI.com requests + alert logic
├── database.py      # SQLite search history (init / save / get / clear)
├── voice.py         # Speech recognition (mic→text) + TTS (text→audio)
├── reports.py       # Export weather data to .txt and .csv
├── config.py        # Constants, thresholds, .env loader
│
├── .env.example     # Template — copy to .env and add your API key
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1 — Clone & install dependencies

```bash
git clone https://github.com/yourname/weather-assistant.git
cd weather-assistant
pip install -r requirements.txt
```

> **PyAudio note (Windows):** if `pip install pyaudio` fails, download the
> pre-built wheel from
> [Christoph Gohlke's page](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)
> and install with `pip install PyAudio‑0.2.14‑cpXX‑cpXX‑win_amd64.whl`.

### 2 — Add your API key

```bash
cp .env.example .env
# open .env and replace  your_api_key_here  with your real key
```

Get a free key at <https://www.weatherapi.com/my/> (free tier allows
1 million calls/month).

### 3 — Run

```bash
python main.py
```

---

## 🖥 UI Overview

```
┌─────────────────────────────────────────────────────────────┐
│ 🌤 Weather Assistant         ☀️ Light    Mon, 01 Jan 2025   │
├─────────────────────────────────────────────────────────────┤
│  [  city name…  ]  [🔍 Search]  [🎤 Voice]  [📍 Locate]  °C/°F │
├─────────────────────────────────────────────────────────────┤
│  🌡 Current  │  📅 Forecast  │  ⚠️ Alerts  │  🕓 History     │
│                                                             │
│  🌤  London, UK        Partly Cloudy                        │
│        18°C                                                 │
│  ┌──────────┬──────────┬──────────┬──────────┐             │
│  │Feels Like│ Humidity │   Wind   │ Pressure │             │
│  │  16°C    │   72%    │ 20 km/h  │ 1012 mb  │             │
│  ├──────────┼──────────┼──────────┼──────────┤             │
│  │ UV Index │Visibility│ Wind Dir │Local Time│             │
│  │    3     │  10 km   │    SW    │ 14:32    │             │
│  └──────────┴──────────┴──────────┴──────────┘             │
├─────────────────────────────────────────────────────────────┤
│ ✅ Last updated: 14:32:01  │  [📄 Export TXT] [📊 Export CSV]│
└─────────────────────────────────────────────────────────────┘
```

---

## ⚙️ Configuration (`config.py`)

| Setting | Default | Description |
|---|---|---|
| `HEAT_THRESHOLD_C` | `35.0` | °C above which a heatwave alert fires |
| `RAIN_THRESHOLD_MM` | `10.0` | mm/day that triggers a heavy rain alert |
| `HUMIDITY_THRESHOLD` | `85` | % humidity for the high-humidity alert |
| `WIND_THRESHOLD_KPH` | `50.0` | km/h for the strong wind alert |
| `FORECAST_DAYS` | `3` | Number of forecast days |
| `DEFAULT_UNIT` | `"C"` | `"C"` for Celsius, `"F"` for Fahrenheit |
| `DEFAULT_THEME` | `"dark"` | `"dark"` or `"light"` |

---

## 🛠 Skills Demonstrated

- **API Integration** — WeatherAPI.com (current, forecast, IP geolocation)
- **GUI Development** — CustomTkinter, threading for non-blocking UI
- **SQLite Database** — schema design, CRUD operations
- **File Handling** — structured TXT and CSV export with `pathlib`
- **Speech Recognition** — `SpeechRecognition` + Google Web Speech API
- **Text-to-Speech** — `pyttsx3` (offline) with Windows SAPI fallback
- **Error Handling** — typed exceptions for network, API, and input errors
- **Clean Architecture** — single-responsibility modules, no circular imports
- **Environment Security** — API key in `.env`, never in source code

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP calls to WeatherAPI |
| `python-dotenv` | Load `.env` into `os.environ` |
| `customtkinter` | Modern themed GUI widgets |
| `Pillow` | Fetch and display weather icons |
| `SpeechRecognition` | Mic → text transcription |
| `pyttsx3` | Offline text → speech |
| `pyaudio` | Microphone access for `SpeechRecognition` |

---

## 📄 License

MIT — free to use, modify, and distribute.
