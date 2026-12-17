# Language Translator - AI Semester Project

AI-powered multilingual translation dashboard built with Python.

**Group Members:** Aneeqa Kousar (247112), Hafsa Imtiaz (247114), Hawwa Aziz (247150), Zahra Farooq (247160), Khadija Younas (247343)

## How to Run (VS Code)
1. Install Python 3.9+ (tick "Add to PATH") and open this folder in VS Code.
2. Open Terminal and run:  `pip install -r requirements.txt`
3. Run:  `python main.py`   (or double-click `run.bat` on Windows)
Internet is required for translation and speech.

## Features
Intro screen with project and members, dashboard, 25+ languages, auto language detection, swap languages,
text-to-speech, copy/save, searchable history (SQLite), analytics charts, background threading.

## Technologies
Python, CustomTkinter/Tkinter, deep-translator, gTTS, langdetect, SQLite3, threading, queue.

## Structure
main.py (entry) | splash.py (intro) | dashboard.py (all pages) | engine.py (translate/detect/speak)
database.py (SQLite) | config.py (settings, members, languages) | utils.py (threads) | data/ (database)
