"""Login and Create Account screens."""
from tkinter import messagebox

import customtkinter as ctk

from bank import BankError
from config import APP_NAME, OUT, theme
from ui.widgets import button, entry, label, on_enter, show_pin_toggle


def _layout(app, heading):
    brand = ctk.CTkFrame(app, width=380, corner_radius=0, fg_color=theme["accent"])
    brand.pack(side="left", fill="y")
    brand.pack_propagate(False)
    label(brand, APP_NAME, 40, True, "#ffffff").pack(pady=(250, 4))
    label(brand, "Simple, secure banking.", 14, color="#ffffff").pack()
    form = ctk.CTkFrame(app, fg_color="transparent")
    form.pack(side="left", expand=True)
    label(form, heading, 26, True).pack(pady=(0, 16))
    return form


def show_login(app):
    form = _layout(app, "Log in")
    number = entry(form, "Account number")
    pin = entry(form, "PIN", secret=True)
    number.pack(pady=6)
    pin.pack(pady=6)
    show_pin_toggle(form, pin).pack(pady=4)
    message = label(form, "", color=OUT, wraplength=300)
    message.pack()

    def submit():
        try:
            app.bank.login(number.get().strip(), pin.get().strip())
        except BankError as error:
            message.configure(text=str(error))
            pin.delete(0, "end")
            return
        app.current_account = number.get().strip()
        app.show("Dashboard")

    button(form, "Log in", submit, width=300).pack(pady=6)
    button(form, "Create new account", app.show_create_account, False, 300).pack()
    on_enter(submit, number, pin)


def show_create_account(app):
    form = _layout(app, "Create account")
    name = entry(form, "Full name")
    pin = entry(form, "4-digit PIN", secret=True)
    confirm = entry(form, "Confirm PIN", secret=True)
    deposit = entry(form, "Initial deposit (optional)")
    fields = (name, pin, confirm, deposit)
    for box in fields:
        box.pack(pady=5)
    show_pin_toggle(form, pin, confirm).pack(pady=4)
    message = label(form, "", color=OUT)
    message.pack()

    def submit():
        try:
            number = app.bank.create_account(*(box.get().strip() for box in fields))
        except BankError as error:
            message.configure(text=str(error))
            return
        messagebox.showinfo("Account Created",
                            f"Your account number is {number}\n\nSave it to log in.")
        app.show_login()

    button(form, "Create account", submit, width=300).pack(pady=6)
    button(form, "Back to login", app.show_login, False, 300).pack()
    on_enter(submit, *fields)
