from datetime import datetime

import customtkinter as ctk

from bank import BankError, money, parse_amount
from config import IN, MUTED, OUT, theme
from ui.widgets import button, entry, label, on_enter, panel, title, tx_row


def show_dashboard(app, body):
    number = app.current_account
    account = app.bank.get(number)
    title(body, f"Welcome, {account['owner']}")

    top = ctk.CTkFrame(body, fg_color="transparent")
    top.pack(fill="x")
    card = ctk.CTkFrame(top, fg_color=theme["accent"], corner_radius=18,
                        width=430, height=160)
    card.pack(side="left")
    card.pack_propagate(False)
    balance_text = f"Rs. {money(account['balance'])}"
    label(card, "NOVA BANK", 13, True, "#ffffff").pack(anchor="w", padx=20, pady=(14, 4))
    balance = label(card, balance_text, 32, True, "#ffffff")
    balance.pack(anchor="w", padx=20)
    label(card, f"{account['owner']}    •••• {number[-4:]}", 13,
          color="#ffffff").pack(anchor="w", padx=20, pady=(10, 0))

    def toggle():
        hidden = balance.cget("text") != balance_text
        balance.configure(text=balance_text if hidden else "Rs. ••••••")
        eye.configure(text="Hide balance" if hidden else "Show balance")

    actions = ctk.CTkFrame(top, fg_color="transparent")
    actions.pack(side="left", padx=20)
    button(actions, "Deposit", lambda: _amount_window(app, "Deposit", app.bank.deposit),
           width=220).pack(pady=4)
    button(actions, "Withdraw", lambda: _amount_window(app, "Withdraw", app.bank.withdraw),
           False, 220).pack(pady=4)
    eye = button(actions, "Hide balance", toggle, False, 220)
    eye.pack(pady=4)

    money_in, money_out = app.bank.monthly_totals(number).get(
        datetime.now().strftime("%Y-%m"), [0, 0])
    cards = ctk.CTkFrame(body, fg_color="transparent")
    cards.pack(fill="x", pady=12)
    for text, value, color in (("Money in this month", money_in, IN),
                               ("Money out this month", money_out, OUT)):
        box = panel(cards)
        box.pack(side="left", expand=True, fill="x", padx=(0, 10))
        label(box, text, 12, color=MUTED).pack(anchor="w", padx=16, pady=(6, 0))
        label(box, f"Rs. {money(value)}", 18, True, color).pack(anchor="w", padx=16,
                                                               pady=(0, 6))

    recent = panel(body)
    recent.pack(fill="x")
    label(recent, "Recent transactions", 14, True).pack(anchor="w", padx=16, pady=(8, 2))
    for tx in reversed(account["history"][-5:]):
        tx_row(recent, (tx["timestamp"][:10], tx["type"], f"Rs. {money(tx['amount'])}"),
               tx["amount"])
    ctk.CTkFrame(recent, height=6, fg_color="transparent").pack()


def _amount_window(app, action_name, action):
    window = ctk.CTkToplevel(app)
    window.title(f"{action_name} Money")
    window.geometry("320x230")
    window.transient(app)
    window.after(100, window.grab_set)
    box = entry(window, "Amount", width=240)
    box.pack(pady=(30, 8))
    message = label(window, "", 12, color=OUT, wraplength=280)
    message.pack()

    def submit():
        try:
            amount = parse_amount(box.get().strip())
            action(app.current_account, amount)
        except BankError as error:
            message.configure(text=str(error))
            return
        window.destroy()
        app.show("Dashboard")
        app.toast(f"{action_name} of Rs. {money(amount)} successful")

    button(window, action_name, submit, width=240).pack(pady=8)
    on_enter(submit, box)
