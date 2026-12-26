"""Main window: sidebar, screen switching and toast messages."""
import customtkinter as ctk

from bank import Bank
from config import APP_NAME, BG, PANEL, theme
from ui.auth import show_create_account, show_login
from ui.dashboard import show_dashboard
from ui.history import show_history
from ui.settings import show_settings
from ui.transfer import show_transfer
from ui.widgets import button, label

SCREENS = {"Dashboard": show_dashboard, "Transfer": show_transfer,
           "History": show_history, "Settings": show_settings}


class BankApp(ctk.CTk):
    def __init__(self):
        self.bank = Bank()
        ctk.set_appearance_mode("dark")
        super().__init__(fg_color=BG)
        self.title(APP_NAME)
        self.geometry("960x640")
        self.resizable(False, False)
        self.current_account = None
        self.show_login()

    def _clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self._clear()
        self.current_account = None
        show_login(self)

    def show_create_account(self):
        self._clear()
        show_create_account(self)

    def show(self, name):
        self._clear()
        side = ctk.CTkFrame(self, width=190, corner_radius=0, fg_color=PANEL)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        label(side, APP_NAME, 20, True).pack(anchor="w", padx=20, pady=(24, 20))
        for item in SCREENS:
            button(side, item, lambda i=item: self.show(i), primary=item == name,
                   width=160).pack(pady=4)
        button(side, "Logout", self.show_login, False, 160).pack(side="bottom", pady=20)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=24, pady=20)
        SCREENS[name](self, body)

    def toast(self, text):
        note = ctk.CTkLabel(self, text=f"✓  {text}", fg_color=theme["accent"],
                            text_color="#ffffff", corner_radius=10, height=44, padx=16)
        note.place(relx=0.97, rely=0.96, anchor="se")
        self.after(2500, lambda: note.winfo_exists() and note.destroy())
