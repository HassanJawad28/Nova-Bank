# Nova Bank

A desktop banking app built with Python and CustomTkinter. It is a learning project, not a real banking system.

## Features
- Create an account and log in with a 4-digit PIN
- Deposit, withdraw and transfer money, with recipient confirmation
- Transaction history with search, filters and a monthly money in/out chart
- Export transactions to Excel
- Change PIN, light/dark mode and colour themes

## Safety measures
- PINs are salted and hashed (PBKDF2)
- Account locks for 5 minutes after 3 wrong PINs
- Money is stored as whole paisa to avoid rounding errors

## Project structure
| File | Job |
|---|---|
| `main.py` | Starts the app |
| `bank.py` | Banking rules |
| `storage.py` | Reads and writes the JSON data |
| `config.py` | Settings and colours |
| `ui/` | All screens |

## Run it
```bash
pip install -r requirements.txt
python main.py
```
The data file is created automatically when you make your first account.

## ScreenShots

### Login and Account
![Login](ScreenShots/login.png)
![Create Account](ScreenShots/Create_Account.png)
![First Login](ScreenShots/first_login.png)

### Dashboard
![Dashboard](ScreenShots/DashBoard.png)
![Dashboard Details](ScreenShots/overview.png)

### Deposit, Withdraw and Transfer
![Deposit](ScreenShots/deposit.png)
![Withdraw](ScreenShots/Withdraw.png)
![Transfer](ScreenShots/transfer.png)

### History and Excel Export
![History](ScreenShots/History.png)
![Export](ScreenShots/Exporting_ExcelFile.png)
![Excel File](ScreenShots/ExcelFileWithData.png)

### Settings and Themes
![Change PIN](ScreenShots/PinChange.png)
![Light Mode](ScreenShots/Light_Appearance.png)
![Purple Theme](ScreenShots/pruple_theme.png)
![Logout](ScreenShots/logout.png)