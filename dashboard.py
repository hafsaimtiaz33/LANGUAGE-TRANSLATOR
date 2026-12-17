"""Main dashboard: Home, Translator, History, Analytics, Technologies, About."""
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import config as C
import database as db
import engine
from utils import run_async

F = "Segoe UI"


def card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=C.CARD, corner_radius=16, **kw)


def heading(parent, title, sub=""):
    box = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(box, text=title, font=(F, 26, "bold"), text_color=C.TEXT).pack(anchor="w")
    if sub:
        ctk.CTkLabel(box, text=sub, font=(F, 13), text_color=C.MUTED).pack(anchor="w")
    return box


def lang_name(code):
    return C.CODE_TO_NAME.get(code, code)


# ----------------------------------------------------------------- HOME
class HomePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        heading(self, f"Welcome to {C.APP_NAME} 👋",
                "Translate text between 25+ languages instantly.").pack(anchor="w", pady=(0, 14))
        self.stats = ctk.CTkFrame(self, fg_color="transparent")
        self.stats.pack(fill="x")
        for i in range(4):
            self.stats.grid_columnconfigure(i, weight=1, uniform="s")
        self.stat_labels = []
        specs = [("Total Translations", "🔁", C.PRIMARY), ("Characters Translated", "🔤", C.ACCENT),
                 ("Today", "📅", C.WARN), ("Top Target Language", "⭐", C.DANGER)]
        for i, (t, ic, col) in enumerate(specs):
            c = card(self.stats)
            c.grid(row=0, column=i, padx=6, pady=6, sticky="nsew")
            ctk.CTkLabel(c, text=ic, font=("Segoe UI Emoji", 26)).pack(anchor="w", padx=16, pady=(12, 0))
            v = ctk.CTkLabel(c, text="0", font=(F, 28, "bold"), text_color=col)
            v.pack(anchor="w", padx=16)
            ctk.CTkLabel(c, text=t, font=(F, 12), text_color=C.MUTED).pack(anchor="w", padx=16, pady=(0, 12))
            self.stat_labels.append(v)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", pady=8)
        for text, page in [("✍  New Translation", "Translator"), ("🕘  View History", "History"),
                           ("📊  Analytics", "Analytics")]:
            ctk.CTkButton(actions, text=text, height=40, font=(F, 14, "bold"),
                          fg_color=C.PRIMARY, hover_color=C.PRIMARY_HOVER, corner_radius=12,
                          command=lambda p=page: app.show(p)).pack(side="left", padx=6)

        ctk.CTkLabel(self, text="Recent Translations", font=(F, 18, "bold"),
                     text_color=C.TEXT).pack(anchor="w", pady=(10, 4))
        self.recent = ctk.CTkFrame(self, fg_color="transparent")
        self.recent.pack(fill="both", expand=True)

    def refresh(self):
        s = db.summary()
        vals = [s["total"], f'{s["chars"]:,}', s["today"],
                lang_name(s["top"]) if s["top"] != "-" else "-"]
        for lab, v in zip(self.stat_labels, vals):
            lab.configure(text=str(v))
        for w in self.recent.winfo_children():
            w.destroy()
        rows = db.all_rows()[:5]
        if not rows:
            ctk.CTkLabel(self.recent, text="No translations yet. Start with the Translator page!",
                         text_color=C.MUTED, font=(F, 13)).pack(anchor="w", pady=10)
        for r in rows:
            c = card(self.recent)
            c.pack(fill="x", pady=4)
            ctk.CTkLabel(c, text=f"{lang_name(r[1])} → {lang_name(r[2])}   •   {r[5]}",
                         font=(F, 11), text_color=C.ACCENT).pack(anchor="w", padx=14, pady=(8, 0))
            ctk.CTkLabel(c, text=_short(r[3]) + "   ➜   " + _short(r[4]), font=(F, 13),
                         text_color=C.TEXT, anchor="w").pack(anchor="w", padx=14, pady=(0, 8))


def _short(t, n=60):
    t = " ".join(t.split())
    return t if len(t) <= n else t[:n] + "…"


# ----------------------------------------------------------- TRANSLATOR
class TranslatorPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.busy = False
        heading(self, "Translator ✍", "Type or paste text, choose languages and translate.").pack(anchor="w")

        bar = card(self)
        bar.pack(fill="x", pady=12)
        names = list(C.LANGUAGES.keys())
        self.src = ctk.CTkOptionMenu(bar, values=["Auto Detect"] + names, width=200, height=38,
                                     fg_color=C.CARD_HOVER, button_color=C.PRIMARY, font=(F, 14))
        self.src.set("Auto Detect")
        self.tgt = ctk.CTkOptionMenu(bar, values=names, width=200, height=38,
                                     fg_color=C.CARD_HOVER, button_color=C.PRIMARY, font=(F, 14))
        self.tgt.set("Urdu")
        self.src.pack(side="left", padx=(16, 8), pady=12)
        ctk.CTkButton(bar, text="⇄", width=44, height=38, font=(F, 18, "bold"),
                      fg_color=C.ACCENT, hover_color="#00B39A", text_color="#06201C",
                      command=self.swap).pack(side="left", padx=4)
        self.tgt.pack(side="left", padx=8)
        self.translate_btn = ctk.CTkButton(bar, text="Translate  ▶", width=150, height=38,
                                           font=(F, 14, "bold"), fg_color=C.PRIMARY,
                                           hover_color=C.PRIMARY_HOVER, command=self.do_translate)
        self.translate_btn.pack(side="right", padx=16)

        boxes = ctk.CTkFrame(self, fg_color="transparent")
        boxes.pack(fill="both", expand=True)
        boxes.grid_columnconfigure((0, 1), weight=1, uniform="b")
        boxes.grid_rowconfigure(0, weight=1)

        left = card(boxes)
        left.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        ctk.CTkLabel(left, text="Source Text", font=(F, 13, "bold"),
                     text_color=C.MUTED).pack(anchor="w", padx=14, pady=(10, 0))
        self.inp = ctk.CTkTextbox(left, font=(F, 16), fg_color=C.BG, text_color=C.TEXT, corner_radius=10, wrap="word")
        self.inp.pack(fill="both", expand=True, padx=12, pady=8)
        self.inp.bind("<KeyRelease>", self._count)
        self.inp.bind("<Control-Return>", lambda e: (self.do_translate(), "break")[1])
        row = ctk.CTkFrame(left, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 10))
        self.counter = ctk.CTkLabel(row, text="0 chars", font=(F, 12), text_color=C.MUTED)
        self.counter.pack(side="left")
        self._btn(row, "🗑 Clear", self.clear, C.DANGER).pack(side="right", padx=3)
        self._btn(row, "🔊 Listen", lambda: self.speak(self.inp, self.src_code()), C.CARD_HOVER).pack(side="right", padx=3)

        right = card(boxes)
        right.grid(row=0, column=1, padx=(6, 0), sticky="nsew")
        ctk.CTkLabel(right, text="Translation", font=(F, 13, "bold"),
                     text_color=C.ACCENT).pack(anchor="w", padx=14, pady=(10, 0))
        self.out = ctk.CTkTextbox(right, font=(F, 16), fg_color=C.BG, text_color=C.TEXT, corner_radius=10, wrap="word")
        self.out.pack(fill="both", expand=True, padx=12, pady=8)
        row2 = ctk.CTkFrame(right, fg_color="transparent")
        row2.pack(fill="x", padx=12, pady=(0, 10))
        self.status = ctk.CTkLabel(row2, text="Ready", font=(F, 12), text_color=C.MUTED)
        self.status.pack(side="left")
        self._btn(row2, "💾 Save", self.save, C.CARD_HOVER).pack(side="right", padx=3)
        self._btn(row2, "📋 Copy", self.copy, C.CARD_HOVER).pack(side="right", padx=3)
        self._btn(row2, "🔊 Listen", lambda: self.speak(self.out, C.LANGUAGES[self.tgt.get()]),
                  C.CARD_HOVER).pack(side="right", padx=3)

    def _btn(self, parent, text, cmd, color):
        return ctk.CTkButton(parent, text=text, width=90, height=30, font=(F, 12),
                             fg_color=color, hover_color=C.PRIMARY, command=cmd)

    def src_code(self):
        n = self.src.get()
        if n == "Auto Detect":
            return engine.detect(self.inp.get("1.0", "end").strip()) or "en"
        return C.LANGUAGES[n]

    def _count(self, _=None):
        n = len(self.inp.get("1.0", "end").strip())
        self.counter.configure(text=f"{n:,} chars")

    def set_status(self, text, color=C.MUTED):
        self.status.configure(text=text, text_color=color)

    def swap(self):
        s, t = self.src.get(), self.tgt.get()
        if s != "Auto Detect":
            self.tgt.set(s)
        self.src.set(t)
        a = self.inp.get("1.0", "end").strip()
        b = self.out.get("1.0", "end").strip()
        self.inp.delete("1.0", "end")
        self.out.delete("1.0", "end")
        if b:
            self.inp.insert("1.0", b)
        if a:
            self.out.insert("1.0", a)
        self._count()

    def clear(self):
        self.inp.delete("1.0", "end")
        self.out.delete("1.0", "end")
        self._count()
        self.set_status("Cleared")

    def copy(self):
        t = self.out.get("1.0", "end").strip()
        if not t:
            return self.set_status("Nothing to copy", C.WARN)
        self.clipboard_clear()
        self.clipboard_append(t)
        self.set_status("Copied to clipboard ✔", C.ACCENT)

    def save(self):
        t = self.out.get("1.0", "end").strip()
        if not t:
            return self.set_status("Nothing to save", C.WARN)
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                            filetypes=[("Text file", "*.txt")],
                                            initialfile="translation.txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(t)
            self.set_status("Saved ✔", C.ACCENT)

    def speak(self, box, code):
        t = box.get("1.0", "end").strip()
        if not t:
            return self.set_status("Nothing to read", C.WARN)
        self.set_status("Generating audio...", C.WARN)

        def done(ok, res):
            if ok:
                self.set_status("Playing audio 🔊", C.ACCENT)
            else:
                self.set_status("Audio unavailable", C.DANGER)
                messagebox.showwarning("Text to Speech", str(res))
        run_async(self, lambda: engine.speak(t, code), done)

    def do_translate(self):
        if self.busy:
            return
        text = self.inp.get("1.0", "end").strip()
        if not text:
            return self.set_status("Please enter some text first", C.WARN)
        s_name, t_name = self.src.get(), self.tgt.get()
        s_code = "auto" if s_name == "Auto Detect" else C.LANGUAGES[s_name]
        t_code = C.LANGUAGES[t_name]
        self.busy = True
        self.translate_btn.configure(state="disabled", text="Translating...")
        self.set_status("Translating...", C.WARN)

        def work():
            res = engine.translate(text, s_code, t_code)
            detected = engine.detect(text) if s_code == "auto" else s_code
            return res, detected

        def done(ok, res):
            self.busy = False
            self.translate_btn.configure(state="normal", text="Translate  ▶")
            if not ok:
                self.set_status("Failed", C.DANGER)
                return messagebox.showerror("Translation Error", str(res))
            result, detected = res
            self.out.delete("1.0", "end")
            self.out.insert("1.0", result)
            used_src = detected or "auto"
            db.add(used_src, t_code, text, result)
            extra = f" (detected: {lang_name(used_src)})" if s_code == "auto" and detected else ""
            self.set_status("Done ✔" + extra, C.ACCENT)
        run_async(self, work, done)

    def load(self, src_text, src_code, tgt_code):
        self.inp.delete("1.0", "end")
        self.inp.insert("1.0", src_text)
        if src_code in C.CODE_TO_NAME:
            self.src.set(lang_name(src_code))
        if tgt_code in C.CODE_TO_NAME:
            self.tgt.set(lang_name(tgt_code))
        self._count()

    def refresh(self):
        pass


# ------------------------------------------------------------- HISTORY
class HistoryPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        heading(self, "History 🕘", "All your saved translations.").pack(anchor="w")
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=10)
        self.search = ctk.CTkEntry(top, placeholder_text="Search history...", width=340, height=38,
                                   font=(F, 14))
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        ctk.CTkButton(top, text="🗑 Clear All", height=38, fg_color=C.DANGER, hover_color="#C23858",
                      font=(F, 13, "bold"), command=self.clear_all).pack(side="right")
        self.listbox = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.listbox.pack(fill="both", expand=True)

    def clear_all(self):
        if messagebox.askyesno("Clear History", "Delete all history permanently?"):
            db.clear()
            self.refresh()

    def remove(self, rid):
        db.delete(rid)
        self.refresh()

    def refresh(self):
        for w in self.listbox.winfo_children():
            w.destroy()
        rows = db.all_rows(self.search.get().strip())
        if not rows:
            ctk.CTkLabel(self.listbox, text="No history found.", text_color=C.MUTED,
                         font=(F, 14)).pack(pady=30)
        for rid, s, t, st, tt, when in rows[:200]:
            c = card(self.listbox)
            c.pack(fill="x", pady=4, padx=2)
            ctk.CTkLabel(c, text=f"{lang_name(s)} → {lang_name(t)}   •   {when}", font=(F, 11),
                         text_color=C.ACCENT).pack(anchor="w", padx=14, pady=(8, 0))
            ctk.CTkLabel(c, text=_short(st, 90), font=(F, 14), text_color=C.TEXT,
                         anchor="w", justify="left").pack(anchor="w", padx=14)
            ctk.CTkLabel(c, text=_short(tt, 90), font=(F, 14), text_color=C.MUTED,
                         anchor="w", justify="left").pack(anchor="w", padx=14)
            r = ctk.CTkFrame(c, fg_color="transparent")
            r.pack(anchor="e", padx=10, pady=(2, 8))
            ctk.CTkButton(r, text="↩ Reuse", width=80, height=28, fg_color=C.PRIMARY,
                          hover_color=C.PRIMARY_HOVER,
                          command=lambda a=st, b=s, d=t: self.app.reuse(a, b, d)).pack(side="left", padx=3)
            ctk.CTkButton(r, text="✕", width=34, height=28, fg_color=C.CARD_HOVER,
                          hover_color=C.DANGER, command=lambda i=rid: self.remove(i)).pack(side="left")


# ----------------------------------------------------------- ANALYTICS
class AnalyticsPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        heading(self, "Analytics 📊", "Insights about your translation usage.").pack(anchor="w")
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, pady=10)
        grid.grid_columnconfigure((0, 1), weight=1, uniform="a")
        grid.grid_rowconfigure(0, weight=1)
        self.c1, self.cv1 = self._chart(grid, 0, "Translations by Target Language")
        self.c2, self.cv2 = self._chart(grid, 1, "Last 7 Days Activity")
        self.cv1.bind("<Configure>", lambda e: self.refresh())

    def _chart(self, parent, col, title):
        c = card(parent)
        c.grid(row=0, column=col, padx=6, sticky="nsew")
        ctk.CTkLabel(c, text=title, font=(F, 15, "bold"), text_color=C.TEXT).pack(anchor="w", padx=16, pady=(12, 0))
        cv = tk.Canvas(c, bg=C.CARD, highlightthickness=0)
        cv.pack(fill="both", expand=True, padx=10, pady=10)
        return c, cv

    @staticmethod
    def _bars(cv, data, color):
        cv.delete("all")
        w, h = max(cv.winfo_width(), 300), max(cv.winfo_height(), 200)
        if not data or max(v for _, v in data) == 0:
            cv.create_text(w / 2, h / 2, text="No data yet — translate something first!",
                           fill=C.MUTED, font=(F, 13))
            return
        top, bottom, left, right = 30, 36, 20, 20
        mx = max(v for _, v in data)
        slot = (w - left - right) / len(data)
        bw = slot * 0.55
        for i, (label, v) in enumerate(data):
            x0 = left + i * slot + (slot - bw) / 2
            bh = (h - top - bottom) * v / mx
            y0 = h - bottom - bh
            cv.create_rectangle(x0, y0, x0 + bw, h - bottom, fill=color, outline="")
            cv.create_text(x0 + bw / 2, y0 - 10, text=str(v), fill=C.TEXT, font=(F, 11, "bold"))
            cv.create_text(x0 + bw / 2, h - bottom + 14, text=_short(label, 9), fill=C.MUTED, font=(F, 10))
        cv.create_line(left, h - bottom, w - right, h - bottom, fill=C.CARD_HOVER)

    def refresh(self):
        self._bars(self.cv1, [(lang_name(c), n) for c, n in db.by_target()], C.PRIMARY)
        self._bars(self.cv2, db.last_7_days(), C.ACCENT)


# --------------------------------------------------------- TECHNOLOGIES
TECH = [
    ("🐍", "Python 3", "Core programming language used to build the entire application."),
    ("🎨", "CustomTkinter / Tkinter", "Modern GUI toolkit used to design the dashboard, pages and widgets."),
    ("🌍", "deep-translator (Google Translate)", "Translation engine that converts text between 25+ languages."),
    ("🔊", "gTTS (Google Text-to-Speech)", "Converts translated text into spoken audio."),
    ("🔎", "langdetect", "Automatically detects the language of the input text (Auto Detect)."),
    ("🗄", "SQLite3", "Lightweight database that stores translation history and statistics."),
    ("⚙", "threading + queue", "Runs translation in the background so the interface never freezes."),
    ("📊", "Tkinter Canvas", "Draws the analytics bar charts without extra libraries."),
]


class TechPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        heading(self, "Technologies Used 🧰", "Everything that powers this project.").pack(anchor="w")
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, pady=10)
        for ic, name, desc in TECH:
            c = card(sc)
            c.pack(fill="x", pady=5, padx=2)
            ctk.CTkLabel(c, text=ic, font=("Segoe UI Emoji", 28)).pack(side="left", padx=16, pady=12)
            b = ctk.CTkFrame(c, fg_color="transparent")
            b.pack(side="left", pady=8)
            ctk.CTkLabel(b, text=name, font=(F, 16, "bold"), text_color=C.TEXT).pack(anchor="w")
            ctk.CTkLabel(b, text=desc, font=(F, 13), text_color=C.MUTED).pack(anchor="w")

    def refresh(self):
        pass


# ---------------------------------------------------------------- ABOUT
class AboutPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        heading(self, "About Project ℹ", f"{C.APP_NAME} v{C.VERSION}").pack(anchor="w")
        sc = ctk.CTkScrollableFrame(self, fg_color="transparent")
        sc.pack(fill="both", expand=True, pady=10)
        info = card(sc)
        info.pack(fill="x", pady=5)
        ctk.CTkLabel(info, text=C.COURSE, font=(F, 16, "bold"), text_color=C.ACCENT).pack(anchor="w", padx=16, pady=(12, 2))
        txt = ("This application translates text between more than 25 languages including Urdu, "
               "English, Hindi, Arabic and more. It detects the input language automatically, "
               "speaks the text aloud, saves history in a database and shows usage analytics.")
        ctk.CTkLabel(info, text=txt, font=(F, 13), text_color=C.TEXT, wraplength=800,
                     justify="left").pack(anchor="w", padx=16, pady=(0, 12))
        feats = card(sc)
        feats.pack(fill="x", pady=5)
        ctk.CTkLabel(feats, text="Features", font=(F, 16, "bold"), text_color=C.ACCENT).pack(anchor="w", padx=16, pady=(12, 2))
        for f in ["Translate 25+ languages", "Auto language detection", "Swap languages in one click",
                  "Text-to-speech (listen to text)", "Copy and save translations", "Searchable history (SQLite)",
                  "Analytics charts", "Non-freezing interface (multi-threading)"]:
            ctk.CTkLabel(feats, text="✔  " + f, font=(F, 13), text_color=C.TEXT).pack(anchor="w", padx=22)
        ctk.CTkLabel(feats, text="").pack()
        mem = card(sc)
        mem.pack(fill="x", pady=5)
        ctk.CTkLabel(mem, text="Group Members", font=(F, 16, "bold"), text_color=C.ACCENT).pack(anchor="w", padx=16, pady=(12, 4))
        for n, r in C.MEMBERS:
            ctk.CTkLabel(mem, text=f"🎓  {n}   —   {r}", font=(F, 14), text_color=C.TEXT).pack(anchor="w", padx=22, pady=1)
        ctk.CTkLabel(mem, text="").pack()

    def refresh(self):
        pass


# ------------------------------------------------------------ DASHBOARD
class Dashboard(ctk.CTkFrame):
    NAV = [("🏠", "Home"), ("✍", "Translator"), ("🕘", "History"),
           ("📊", "Analytics"), ("🧰", "Technologies"), ("ℹ", "About")]

    def __init__(self, master):
        super().__init__(master, fg_color=C.BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, fg_color=C.SIDEBAR, width=230, corner_radius=0)
        side.grid(row=0, column=0, sticky="nsew")
        side.grid_propagate(False)
        ctk.CTkLabel(side, text="🌐 Translator", font=(F, 22, "bold"), text_color=C.TEXT).pack(pady=(24, 2))
        ctk.CTkLabel(side, text="AI Semester Project", font=(F, 11), text_color=C.MUTED).pack(pady=(0, 20))
        self.nav_btns = {}
        for ic, name in self.NAV:
            b = ctk.CTkButton(side, text=f"  {ic}   {name}", anchor="w", height=42, corner_radius=10,
                              font=(F, 14, "bold"), fg_color="transparent", text_color=C.TEXT,
                              hover_color=C.CARD_HOVER, command=lambda n=name: self.show(n))
            b.pack(fill="x", padx=14, pady=3)
            self.nav_btns[name] = b
        for n, _ in reversed(C.MEMBERS):
            ctk.CTkLabel(side, text=n, font=(F, 11), text_color=C.MUTED).pack(side="bottom")
        ctk.CTkLabel(side, text="GROUP MEMBERS", font=(F, 11, "bold"), text_color=C.ACCENT).pack(side="bottom", pady=(0, 4))

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.pages = {
            "Home": HomePage(self.content, self), "Translator": TranslatorPage(self.content, self),
            "History": HistoryPage(self.content, self), "Analytics": AnalyticsPage(self.content, self),
            "Technologies": TechPage(self.content, self), "About": AboutPage(self.content, self),
        }
        for p in self.pages.values():
            p.grid(row=0, column=0, sticky="nsew")
        self.show("Home")

    def show(self, name):
        for n, b in self.nav_btns.items():
            b.configure(fg_color=C.PRIMARY if n == name else "transparent")
        page = self.pages[name]
        page.tkraise()
        page.refresh()
        if name == "Analytics":
            self.after(100, page.refresh)

    def reuse(self, text, s, t):
        self.pages["Translator"].load(text, s, t)
        self.show("Translator")
