"""Language Translator - AI Semester Project. Run:  python main.py"""
import customtkinter as ctk
import config as C
import database as db
from splash import Splash
from dashboard import Dashboard


def main():
    db.init_db()
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = ctk.CTk()
    app.title(f"{C.APP_NAME} - {C.COURSE}")
    app.configure(fg_color=C.BG)
    w, h = 1240, 760
    x = max((app.winfo_screenwidth() - w) // 2, 0)
    y = max((app.winfo_screenheight() - h) // 2 - 20, 0)
    app.geometry(f"{w}x{h}+{x}+{y}")
    app.minsize(1100, 680)

    holder = {}

    def start():
        holder["splash"].destroy()
        Dashboard(app).pack(fill="both", expand=True)

    holder["splash"] = Splash(app, start)
    holder["splash"].pack(fill="both", expand=True)
    app.mainloop()


if __name__ == "__main__":
    main()
