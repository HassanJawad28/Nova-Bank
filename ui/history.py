from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from bank import money
from config import PANEL, TEXT, theme
from ui.widgets import button, entry, label, panel, title, tx_row


def show_history(app, body):
    history = app.bank.get(app.current_account)["history"]
    title(body, "Transaction history")
    bar = ctk.CTkFrame(body, fg_color="transparent")
    bar.pack(fill="x")
    search = entry(bar, "Search", width=170)
    search.pack(side="left", padx=(0, 8))
    kind = ctk.CTkSegmentedButton(bar, values=["All", "Deposit", "Withdraw", "Transfer"],
                                  selected_color=theme["accent"],
                                  selected_hover_color=theme["accent"], height=36,
                                  command=lambda value: refresh())
    kind.set("All")
    kind.pack(side="left")
    button(bar, "Export Excel", lambda: _export(history), False, 100).pack(side="right")

    head = panel(body)
    head.pack(fill="x", pady=(10, 0))
    tx_row(head, ("Date", "Type", "Amount", "Balance after"), bold=True)
    table = ctk.CTkScrollableFrame(body, height=160, fg_color=PANEL)
    table.pack(fill="x")

    def refresh():
        for widget in table.winfo_children():
            widget.destroy()
        words = search.get().strip().lower()
        for tx in reversed(history):
            line = f"{tx['timestamp']} {tx['type']} {money(tx['amount'])}".lower()
            if kind.get() != "All" and not tx["type"].startswith(kind.get()):
                continue
            if words in line:
                tx_row(table, (tx["timestamp"][:10], tx["type"],
                               f"Rs. {money(tx['amount'])}",
                               f"Rs. {money(tx['balance_after'])}"), tx["amount"])

    search.bind("<KeyRelease>", lambda e: refresh())
    refresh()
    _chart(app, body)


def _chart(app, body):
    totals = dict(list(app.bank.monthly_totals(app.current_account).items())[-6:])
    mode = 0 if ctk.get_appearance_mode() == "Light" else 1
    back, text = PANEL[mode], TEXT[mode]
    label(body, "Money in and out by month", 14, True).pack(anchor="w", pady=(8, 2))
    figure = Figure(figsize=(7, 2.3), dpi=100, facecolor=back)
    axes = figure.add_subplot(111, facecolor=back)
    spots = range(len(totals))
    for shift, index, name, color in ((-0.2, 0, "Money in", "#0f9d58"),
                                      (0.2, 1, "Money out", "#d9822b")):
        bars = axes.bar([s + shift for s in spots], [v[index] / 100 for v in totals.values()],
                        width=0.35, label=name, color=color)
        axes.bar_label(bars, fmt="{:,.0f}", color=text, fontsize=8)
    axes.set_xticks(list(spots), list(totals))
    axes.tick_params(colors=text, labelsize=8)
    axes.margins(y=0.25)
    axes.legend(fontsize=8, frameon=False, labelcolor=text)
    figure.tight_layout()
    canvas = FigureCanvasTkAgg(figure, master=body)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="x")


def _export(history):
    path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                        initialfile="transactions.xlsx",
                                        filetypes=[("Excel files", "*.xlsx")])
    if not path:
        return

    book = Workbook()
    sheet = book.active
    sheet.title = "Transactions"
    sheet.append(["Date", "Type", "Amount (Rs.)", "Balance (Rs.)"])
    for tx in history:
        sheet.append([datetime.strptime(tx["timestamp"], "%Y-%m-%d %H:%M:%S"), tx["type"],
                      tx["amount"] / 100, tx["balance_after"] / 100])

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=theme["accent"].lstrip("#"))
    for date, _, amount, balance in sheet.iter_rows(min_row=2):
        date.number_format = "dd-mmm-yyyy  hh:mm"
        amount.number_format = balance.number_format = "#,##0.00"
    for column, width in zip("ABCD", (22, 32, 18, 18)):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"

    try:
        book.save(path)
    except OSError as error:  # usually the file is still open in Excel
        messagebox.showerror("Export Failed", str(error))
        return
    messagebox.showinfo("Exported", f"Saved to {path}")
