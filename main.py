"""
main.py - Entry point for Weather Assistant.

Run:
    python main.py
"""

from gui import WeatherApp


def main() -> None:
    app = WeatherApp()
    app.mainloop()


if __name__ == "__main__":
    main()
