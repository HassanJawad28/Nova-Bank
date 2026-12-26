import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "accounts_data.json")

APP_NAME = "Nova Bank"
FONT = "Segoe UI"

# (light mode, dark mode)
BG = ("#f4f6f8", "#121417")
PANEL = ("#ffffff", "#1b1f24")
TEXT = ("#161a1e", "#f1f3f5")
MUTED = ("#56616c", "#a3adb8")
IN = ("#0f7a45", "#4ade80")
OUT = ("#b3261e", "#ff8a80")

THEMES = {"Burgundy": "#7b2d3b", "Blue": "#1d5fd0", "Purple": "#6b3fc0"}
theme = {"accent": THEMES["Burgundy"]}  # changed from the Settings screen
