"""Translation engine: translate, detect language, text-to-speech."""
import os
import sys
import json
import time
import urllib.parse
import urllib.request
import subprocess
import tempfile
from deep_translator import GoogleTranslator

MAX_CHUNK = 4500


def _chunks(text, size=MAX_CHUNK):
    """Split long text on line/sentence boundaries."""
    parts, cur = [], ""
    for line in text.splitlines(keepends=True):
        if len(cur) + len(line) > size and cur:
            parts.append(cur)
            cur = ""
        while len(line) > size:
            parts.append(line[:size])
            line = line[size:]
        cur += line
    if cur:
        parts.append(cur)
    return parts


def _http_json(url, data=None, timeout=15):
    """HTTP GET/POST returning parsed JSON."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                             "(KHTML, like Gecko) Chrome/120 Safari/537.36"}
    body = urllib.parse.urlencode(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _google_gtx(text, source, target):
    """Method 1: Google's public gtx endpoint (separate limits from method 2)."""
    out = []
    for chunk in _chunks(text, 1500):
        url = ("https://translate.googleapis.com/translate_a/single?client=gtx"
               f"&sl={source}&tl={target}&dt=t")
        data = _http_json(url, {"q": chunk})
        out.append("".join(seg[0] for seg in data[0] if seg and seg[0]))
    return "".join(out)


def _google_deep(text, source, target):
    """Method 2: deep-translator library."""
    translator = GoogleTranslator(source=source, target=target)
    return "".join(translator.translate(c) or "" for c in _chunks(text))


def _mymemory(text, source, target):
    """Method 3: MyMemory free API (needs a real source language code)."""
    if source == "auto":
        source = detect(text) or "en"
    out = []
    for chunk in _chunks(text, 450):
        url = ("https://api.mymemory.translated.net/get?" +
               urllib.parse.urlencode({"q": chunk, "langpair": f"{source}|{target}"}))
        data = _http_json(url)
        if str(data.get("responseStatus")) != "200":
            raise RuntimeError(data.get("responseDetails", "MyMemory error"))
        out.append(data["responseData"]["translatedText"])
    return "".join(out)


def translate(text, source="auto", target="en"):
    """Translate text. Tries 3 services in order so a rate limit on one never stops the app."""
    text = text.strip()
    if not text:
        raise ValueError("Please enter some text to translate.")
    errors = []
    for name, func in (("Google", _google_gtx), ("Google-2", _google_deep),
                       ("MyMemory", _mymemory)):
        for attempt in range(2):
            try:
                result = func(text, source, target)
                if result and result.strip():
                    return result
                raise RuntimeError("empty result")
            except Exception as exc:  # try next attempt / service
                errors.append(f"{name}: {exc}")
                time.sleep(0.6)
    raise RuntimeError(
        "Translation failed. Please check your internet connection, wait a minute and "
        "try again (or use another network / mobile hotspot).\n\n"
        f"Details: {errors[-1] if errors else 'unknown error'}")


def detect(text):
    """Detect language code of text (returns None if unavailable)."""
    try:
        from langdetect import detect as _detect
        code = _detect(text)
        return "zh-CN" if code.startswith("zh") else code
    except Exception:
        return None


def speak(text, lang):
    """Convert text to speech (mp3) with gTTS and open with the default player."""
    from gtts import gTTS
    try:
        path = os.path.join(tempfile.gettempdir(), "lt_speech.mp3")
        gTTS(text=text[:1000], lang=lang).save(path)
    except Exception as exc:
        raise RuntimeError(
            "Speech is not available for this language or there is no internet.\n"
            f"Details: {exc}") from exc
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])