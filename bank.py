"""Banking rules. No GUI code here. All money is stored as whole paisa (int)."""
import hashlib
import hmac
import os
import random
import time
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from storage import backup_accounts, load_accounts, save_accounts

MAX_ATTEMPTS = 3
LOCK_SECONDS = 300
MAX_RUPEES = 1_000_000_000


class BankError(Exception):
    """A message that can be shown to the user."""


def _hash(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salt), 200_000).hex()


def to_paisa(rupees) -> int:
    return int((Decimal(str(rupees)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def money(paisa: int) -> str:
    return f"{Decimal(paisa) / 100:,.2f}"


def parse_amount(raw: str, allow_zero: bool = False) -> int:
    try:
        value = Decimal(raw)
    except InvalidOperation:
        raise BankError("Enter a valid amount.") from None
    if not value.is_finite() or value < 0 or value > MAX_RUPEES:
        raise BankError("Enter a valid amount.")
    paisa = to_paisa(value)
    if paisa == 0 and not allow_zero:
        raise BankError("Amount must be at least Rs. 0.01.")
    return paisa


def _check_new_pin(pin: str, confirm: str):
    if not (pin.isdigit() and len(pin) == 4):
        raise BankError("PIN must be exactly 4 digits.")
    if pin != confirm:
        raise BankError("PINs do not match.")


def _set_pin(account: dict, pin: str):
    account["salt"] = os.urandom(16).hex()
    account["pin_hash"] = _hash(pin, account["salt"])


class Bank:
    def __init__(self):
        self.accounts = load_accounts()
        self._upgrade_to_paisa()

    def _upgrade_to_paisa(self):
        old = [a for a in self.accounts.values() if a.get("unit") != "paisa"]
        if not old:
            return
        backup_accounts()
        for account in old:
            account["balance"] = to_paisa(account["balance"])
            for tx in account.get("history", []):
                tx["amount"] = to_paisa(tx["amount"])
                tx["balance_after"] = to_paisa(tx["balance_after"])
            account["unit"] = "paisa"
        save_accounts(self.accounts)

    def get(self, number: str) -> dict:
        return self.accounts[number]

    def login(self, number: str, pin: str):
        """Raises BankError if the login fails."""
        account = self.accounts.get(number)
        if account is None:
            raise BankError("Invalid account number or PIN.")
        wait = int(account.get("locked_until", 0) - time.time())
        if wait > 0:
            raise BankError(f"Account locked. Try again in {wait} seconds.")

        if "salt" in account:
            attempt = _hash(pin, account["salt"])
        else:  # account created by the old version
            attempt = hashlib.sha256(pin.encode()).hexdigest()

        if not hmac.compare_digest(attempt, account["pin_hash"]):
            account["failed"] = account.get("failed", 0) + 1
            message = "Invalid account number or PIN."
            if account["failed"] >= MAX_ATTEMPTS:
                account["failed"] = 0
                account["locked_until"] = time.time() + LOCK_SECONDS
                message = "Too many wrong PINs. Account locked for 5 minutes."
            save_accounts(self.accounts)
            raise BankError(message)

        account["failed"] = 0
        account.pop("locked_until", None)
        if "salt" not in account:
            _set_pin(account, pin)
        save_accounts(self.accounts)

    def create_account(self, name, pin, confirm, deposit_raw) -> str:
        if not name:
            raise BankError("Enter your full name.")
        _check_new_pin(pin, confirm)
        deposit = parse_amount(deposit_raw or "0", allow_zero=True)

        number = str(random.randint(10**9, 10**10 - 1))
        while number in self.accounts:
            number = str(random.randint(10**9, 10**10 - 1))

        account = {"owner": name, "balance": 0, "unit": "paisa", "history": [],
                   "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        _set_pin(account, pin)
        self._change(account, "Account Opened", deposit)
        self.accounts[number] = account
        save_accounts(self.accounts)
        return number

    def change_pin(self, number, old, new, confirm):
        self.login(number, old)
        _check_new_pin(new, confirm)
        _set_pin(self.get(number), new)
        save_accounts(self.accounts)

    def deposit(self, number: str, amount: int):
        self._change(self.get(number), "Deposit", amount)
        save_accounts(self.accounts)

    def withdraw(self, number: str, amount: int):
        account = self.get(number)
        self._check_funds(account, amount)
        self._change(account, "Withdraw", -amount)
        save_accounts(self.accounts)

    def recipient_name(self, sender: str, target: str) -> str:
        if target == sender:
            raise BankError("Cannot transfer to your own account.")
        if target not in self.accounts:
            raise BankError("Recipient account not found.")
        return self.accounts[target]["owner"]

    def transfer(self, sender: str, target: str, amount: int):
        self.recipient_name(sender, target)
        source = self.get(sender)
        self._check_funds(source, amount)
        self._change(source, f"Transfer to {target}", -amount)
        self._change(self.get(target), f"Transfer from {sender}", amount)
        save_accounts(self.accounts)

    @staticmethod
    def _check_funds(account, amount):
        if amount > account["balance"]:
            raise BankError("Insufficient balance.")

    @staticmethod
    def _change(account, tx_type, amount):
        account["balance"] += amount
        account.setdefault("history", []).append({
            "type": tx_type,
            "amount": amount,
            "balance_after": account["balance"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        })

    def monthly_totals(self, number: str) -> dict:
        """{"2026-10": [money_in, money_out]} in paisa, oldest first."""
        totals = {}
        for tx in self.get(number)["history"]:
            month = totals.setdefault(tx["timestamp"][:7], [0, 0])
            if tx["amount"] >= 0:
                month[0] += tx["amount"]
            else:
                month[1] -= tx["amount"]
        return dict(sorted(totals.items()))
