"""Intro screen: project name + group members, then 'Get Started'."""
import customtkinter as ctk
import config as C


class Splash(ctk.CTkFrame):
    def __init__(self, master, on_start):
        super().__init__(master, fg_color=C.BG)
        self.on_start = on_start
        self.progress_val = 0.0

        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(wrap, text="🌐", font=("Segoe UI Emoji", 64)).pack()
        ctk.CTkLabel(wrap, text=C.APP_NAME.upper(),
                     font=("Segoe UI", 46, "bold"), text_color=C.TEXT).pack(pady=(4, 0))
        ctk.CTkLabel(wrap, text=C.APP_TAGLINE, font=("Segoe UI", 16),
                     text_color=C.ACCENT).pack(pady=(2, 0))
        ctk.CTkLabel(wrap, text=C.COURSE, font=("Segoe UI", 13),
                     text_color=C.MUTED).pack(pady=(2, 22))

        ctk.CTkLabel(wrap, text="GROUP MEMBERS", font=("Segoe UI", 13, "bold"),
                     text_color=C.MUTED).pack(pady=(0, 8))
        grid = ctk.CTkFrame(wrap, fg_color="transparent")
        grid.pack()
        for i, (name, roll) in enumerate(C.MEMBERS):
            card = ctk.CTkFrame(grid, fg_color=C.CARD, corner_radius=14,
                                border_width=1, border_color=C.PRIMARY)
            card.grid(row=i // 3, column=i % 3, padx=8, pady=8)
            ctk.CTkLabel(card, text="🎓", font=("Segoe UI Emoji", 26)).pack(padx=26, pady=(12, 0))
            ctk.CTkLabel(card, text=name, font=("Segoe UI", 15, "bold"),
                         text_color=C.TEXT).pack(padx=20)
            ctk.CTkLabel(card, text=roll, font=("Segoe UI", 13),
                         text_color=C.ACCENT).pack(padx=20, pady=(0, 12))

        self.bar = ctk.CTkProgressBar(wrap, width=420, progress_color=C.ACCENT,
                                      fg_color=C.CARD)
        self.bar.set(0)
        self.bar.pack(pady=(24, 6))
        self.status = ctk.CTkLabel(wrap, text="Loading modules...",
                                   font=("Segoe UI", 12), text_color=C.MUTED)
        self.status.pack()
        self.btn = ctk.CTkButton(wrap, text="Get Started  →", width=240, height=46,
                                 font=("Segoe UI", 16, "bold"), corner_radius=23,
                                 fg_color=C.PRIMARY, hover_color=C.PRIMARY_HOVER,
                                 state="disabled", command=self.on_start)
        self.btn.pack(pady=(14, 0))
        self.after(200, self._animate)

    def _animate(self):
        self.progress_val += 0.04
        self.bar.set(min(self.progress_val, 1.0))
        if self.progress_val < 1.0:
            self.after(40, self._animate)
        else:
            self.status.configure(text="Ready ✔", text_color=C.ACCENT)
            self.btn.configure(state="normal")
