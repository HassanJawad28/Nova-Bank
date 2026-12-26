import customtkinter as ctk

from bank import BankError
from config import OUT, THEMES, theme
from ui.widgets import button, entry, label, on_enter, panel, show_pin_toggle, title


def _section(body, heading):
    box = panel(body)
    box.pack(fill="x", pady=6)
    label(box, heading, 14, True).pack(anchor="w", padx=16, pady=(10, 4))
    row = ctk.CTkFrame(box, fg_color="transparent")
    row.pack(anchor="w", padx=16, pady=(0, 12))
    return box, row


def show_settings(app, body):
    title(body, "Settings")

    box, row = _section(body, "Change PIN")
    fields = [entry(row, text, True, 210) for text in ("Current PIN", "New PIN", "Confirm new PIN")]
    for field in fields:
        field.pack(side="left", padx=(0, 8))
    show_pin_toggle(box, *fields).pack(anchor="w", padx=16)
    message = label(box, "", 12, color=OUT)
    message.pack(anchor="w", padx=16)

    def save():
        try:
            app.bank.change_pin(app.current_account, *(f.get().strip() for f in fields))
        except BankError as error:
            if app.bank.get(app.current_account).get("locked_until"):
                app.show_login()
                app.toast(str(error))
            else:
                message.configure(text=str(error))
            return
        app.show("Settings")
        app.toast("PIN changed")

    button(box, "Save PIN", save).pack(anchor="w", padx=16, pady=(0, 12))
    on_enter(save, *fields)

    def set_mode(mode):
        ctk.set_appearance_mode(mode)
        app.show("Settings")

    def set_theme(name):
        theme["accent"] = THEMES[name]
        app.show("Settings")

    _, row = _section(body, "Appearance")
    for mode in ("Dark", "Light"):
        button(row, mode, lambda m=mode: set_mode(m),
               ctk.get_appearance_mode() == mode).pack(side="left", padx=(0, 8))

    _, row = _section(body, "Colour theme")
    for name, color in THEMES.items():
        ctk.CTkButton(row, text=name, width=100, height=40, fg_color=color, hover_color=color,
                      command=lambda n=name: set_theme(n)).pack(side="left", padx=(0, 8))
