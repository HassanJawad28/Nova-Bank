from tkinter import messagebox

from storage import DataError
from ui.app import BankApp


def main():
    try:
        app = BankApp()
    except DataError as error:
        messagebox.showerror("Data Error", str(error))
        return
    app.mainloop()


if __name__ == "__main__":
    main()
