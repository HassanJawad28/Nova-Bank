import customtkinter as ctk

from bank import BankError, money, parse_amount
from config import OUT, theme
from ui.widgets import button, entry, label, on_enter, panel, title


def show_transfer(app, body):
    sender = app.current_account
    title(body, "Send money")
    label(body, f"Available balance: Rs. {money(app.bank.get(sender)['balance'])}",
          15, True).pack(anchor="w", pady=(0, 10))
    target = entry(body, "Recipient account number", width=420)
    amount = entry(body, "Amount (Rs.)", width=420)
    target.pack(anchor="w", pady=6)
    amount.pack(anchor="w", pady=6)

    quick = ctk.CTkFrame(body, fg_color="transparent")
    quick.pack(anchor="w", pady=6)

    def fill(value):
        amount.delete(0, "end")
        amount.insert(0, str(value))

    for value in (500, 1000, 5000):
        button(quick, f"Rs. {value:,}", lambda v=value: fill(v), False, 100).pack(
            side="left", padx=(0, 8))

    message = label(body, "", color=OUT)
    message.pack(anchor="w")
    confirm_box = panel(body, border_width=1, border_color=theme["accent"])

    def review():
        confirm_box.pack_forget()
        for widget in confirm_box.winfo_children():
            widget.destroy()
        message.configure(text="")
        number = target.get().strip()
        try:
            value = parse_amount(amount.get().strip())
            name = app.bank.recipient_name(sender, number)
        except BankError as error:
            message.configure(text=str(error))
            return

        def send():
            try:
                app.bank.transfer(sender, number, value)
            except BankError as error:
                message.configure(text=str(error))
                return
            app.show("Transfer")
            app.toast(f"Rs. {money(value)} sent to {name}")

        label(confirm_box, f"Send Rs. {money(value)} to {name} ({number})?", 14,
              True).pack(side="left", padx=16, pady=14)
        button(confirm_box, "Confirm", send, width=100).pack(side="right", padx=(4, 12))
        button(confirm_box, "Cancel", confirm_box.pack_forget, False, 90).pack(side="right")
        confirm_box.pack(fill="x", pady=10)

    button(body, "Send", review, width=420).pack(anchor="w", pady=6)
    on_enter(review, target, amount)
    # An edited field must be reviewed again before it can be sent.
    for box in (target, amount):
        box.bind("<KeyRelease>", lambda e: e.keysym != "Return" and confirm_box.pack_forget())
    for child in quick.winfo_children():
        child.bind("<Button-1>", lambda e: confirm_box.pack_forget(), add="+")
