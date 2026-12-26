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

## Screenshots

### Login and Account
![Login](screenshots/login.png)
![Create Account](screenshots/Create_Account.png)
![First Login](screenshots/first_login.png)

### Dashboard
![Dashboard](screenshots/DashBoard.png)
![Dashboard Details](screenshots/overview.png)

### Deposit, Withdraw and Transfer
![Deposit](screenshots/deposit.png)
![Withdraw](screenshots/Withdraw.png)
![Transfer](screenshots/transfer.png)

### History and Excel Export
![History](screenshots/History.png)
![Export](screenshots/Exporting_ExcelFile.png)
![Excel File](screenshots/ExcelFileWithData.png)

### Settings and Themes
![Change PIN](screenshots/PinChange.png)
![Light Mode](screenshots/Light_Appearance.png)
![Purple Theme](screenshots/pruple_theme.png)
![Logout](screenshots/logout.png)