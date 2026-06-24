"""
voice.py - Speech input (mic → text) and speech output (text → audio).

Public functions
----------------
listen_for_city()    -> str | None   (returns transcribed city or None on error)
speak(text)          -> None
"""

from __future__ import annotations

import threading


# ── speech recognition ────────────────────────────────────────────────────────

def listen_for_city() -> str | None:
    """
    Record from the default microphone and return the transcribed text.

    Returns None (without raising) on any error so the GUI can handle it
    gracefully (e.g., show a toast message instead of crashing).
    """
    try:
        import speech_recognition as sr
    except ImportError:
        print("[voice] speech_recognition not installed — pip install SpeechRecognition")
        return None

    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)

        text: str = recognizer.recognize_google(audio)
        return text.strip()

    except sr.WaitTimeoutError:
        print("[voice] No speech detected within timeout.")
        return None
    except sr.UnknownValueError:
        print("[voice] Could not understand audio.")
        return None
    except sr.RequestError as exc:
        print(f"[voice] Google Speech API error: {exc}")
        return None
    except Exception as exc:               # microphone not available, etc.
        print(f"[voice] Unexpected error: {exc}")
        return None


# ── text-to-speech ────────────────────────────────────────────────────────────

def speak(text: str) -> None:
    """
    Speak *text* asynchronously so the GUI stays responsive.

    Tries pyttsx3 first (offline, cross-platform).
    Falls back to the Windows SAPI PowerShell method from the original script.
    """

    def _speak_thread() -> None:
        # ── attempt 1: pyttsx3 (preferred) ───────────────────────────────
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 160)
            engine.say(text)
            engine.runAndWait()
            return
        except Exception:
            pass

        # ── attempt 2: Windows PowerShell SAPI (fallback) ─────────────────
        try:
            import os
            safe = text.replace("'", "")   # strip apostrophes to avoid PS injection
            cmd = (
                f"powershell -c \""
                f"Add-Type -AssemblyName System.Speech;"
                f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{safe}')\""
            )
            os.system(cmd)
        except Exception as exc:
            print(f"[voice] TTS failed: {exc}")

    threading.Thread(target=_speak_thread, daemon=True).start()
