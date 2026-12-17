"""Global configuration: project info, group members, colors and languages."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "translator.db"

APP_NAME = "Language Translator"
APP_TAGLINE = "AI-Powered Multilingual Translation Dashboard"
COURSE = "Artificial Intelligence - Semester Project"
VERSION = "1.0"

# Group members (edit here if any roll number needs correction)
MEMBERS = [
    ("Aneeqa Kousar", "247112"),
    ("Hafsa Imtiaz", "247114"),
    ("Hawwa Aziz", "247150"),
    ("Zahra Farooq", "247160"),
    ("Khadija Younas", "247343"),
]

# Color palette
BG = "#0B1020"
SIDEBAR = "#10172B"
CARD = "#161F3A"
CARD_HOVER = "#1E2A4D"
PRIMARY = "#6C5CE7"
PRIMARY_HOVER = "#5A4BD1"
ACCENT = "#00D1B2"
WARN = "#FDCB6E"
DANGER = "#E74C6F"
TEXT = "#EAF0FF"
MUTED = "#8E9AC0"

# Language name -> code (Google Translate codes)
LANGUAGES = {
    "English": "en", "Urdu": "ur", "Hindi": "hi", "Arabic": "ar",
    "Punjabi": "pa", "Persian": "fa", "Bengali": "bn", "Turkish": "tr",
    "French": "fr", "German": "de", "Spanish": "es", "Italian": "it",
    "Portuguese": "pt", "Russian": "ru", "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja", "Korean": "ko", "Indonesian": "id", "Malay": "ms",
    "Dutch": "nl", "Swedish": "sv", "Polish": "pl", "Greek": "el",
    "Thai": "th", "Vietnamese": "vi", "Ukrainian": "uk",
}
CODE_TO_NAME = {v: k for k, v in LANGUAGES.items()}
