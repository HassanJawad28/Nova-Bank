"""Reading and writing the accounts file."""
import json
import os
import shutil

from config import DATA_FILE


class DataError(Exception):
    pass


def load_accounts() -> dict:
    """Returns {account_number: {owner, pin_hash, balance, history, created_at}}."""
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (ValueError, OSError) as error:
        # Never continue with empty data: the next save would erase every account.
        raise DataError(f"Could not read {DATA_FILE}\n\n{error}") from error


def save_accounts(accounts: dict):
    temp_file = DATA_FILE + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)
    os.replace(temp_file, DATA_FILE)  # swaps the file in one step


def backup_accounts():
    """Keeps one copy of the data as it was before an upgrade."""
    backup = DATA_FILE + ".bak"
    if os.path.exists(DATA_FILE) and not os.path.exists(backup):
        shutil.copy(DATA_FILE, backup)
