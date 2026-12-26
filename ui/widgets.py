"""Shared building blocks so every screen looks the same."""
import customtkinter as ctk

from config import FONT, IN, MUTED, OUT, PANEL, TEXT, theme


def label(parent, text, size=13, bold=False, color=TEXT, **kwargs):
    font = (FONT, size, "bold" if bold else "normal")
    return ctk.CTkLabel(parent, text=text, font=font, text_color=color, **kwargs)


def title(parent, text):
    label(parent, text, 22, True).pack(anchor="w", pady=(0, 10))


def panel(parent, **kwargs):
    return ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=14, **kwargs)


def button(parent, text, command, primary=True, width=140, **kwargs):
    accent = theme["accent"]
    return ctk.CTkButton(
        parent, text=text, command=command, width=width, height=40, corner_radius=10,
        font=(FONT, 13, "bold"), fg_color=accent if primary else "transparent",
        hover_color=accent if primary else ("#e3e8ec", "#2b3138"),
        text_color="#ffffff" if primary else TEXT,
        border_width=0 if primary else 1, border_color=accent, **kwargs)


def entry(parent, placeholder, secret=False, width=300):
    return ctk.CTkEntry(parent, placeholder_text=placeholder, show="*" if secret else "",
                        width=width, height=40, font=(FONT, 13))


def on_enter(command, *entries):
    for box in entries:
        box.bind("<Return>", lambda event: command())


def show_pin_toggle(parent, *entries):
    shown = ctk.BooleanVar(value=False)

    def toggle():
        for box in entries:
            box.configure(show="" if shown.get() else "*")

    return ctk.CTkCheckBox(parent, text="Show PIN", variable=shown, command=toggle,
                           fg_color=theme["accent"], hover_color=theme["accent"],
                           font=(FONT, 12))


def tx_row(parent, values, amount=None, bold=False):
    """One table line: date, type, amount and (optionally) balance after."""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(fill="x", padx=12, pady=1)
    row.grid_columnconfigure(1, weight=1)
    for column, text in enumerate(values):
        color = TEXT if bold else MUTED if column == 0 else TEXT
        if column == 2 and amount is not None:
            color = IN if amount >= 0 else OUT
        label(row, text, 12, bold, color, width=(100, 180, 130, 130)[column],
              anchor="e" if column > 1 else "w").grid(row=0, column=column, sticky="ew")
