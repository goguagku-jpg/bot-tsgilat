@echo off
echo Installing Python packages...
pip install python-telegram-bot playwright pytz python-dotenv sqlite-utils

echo Installing Playwright browsers...
playwright install
playwright install msedge

echo Setting up database...
python -c "import sqlite3; conn = sqlite3.connect('registrations.db'); conn.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, telegram_id TEXT, first_name TEXT, last_name TEXT, dob TEXT, nationality TEXT, passport_no TEXT, passport_expiry TEXT, phone TEXT, destination_country TEXT, application_reference TEXT, status TEXT DEFAULT 'pending', status_msg TEXT, created_at TEXT DEFAULT (datetime('now')), updated_at TEXT DEFAULT (datetime('now')))'''); conn.close()"

echo Starting bot and worker...
start cmd /k "python main.py"
start cmd /k "python worker.py --init-login"

echo Setup complete! Please check the new windows for bot and worker status.
pause