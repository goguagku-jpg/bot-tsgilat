import os
from dotenv import load_dotenv

load_dotenv()

# Browser Configuration
HEADLESS = os.getenv('HEADLESS', 'false').lower() == 'true'
MAX_CONCURRENT_WORKERS = int(os.getenv('MAX_CONCURRENT_WORKERS', '1'))
RETRY_DELAY = int(os.getenv('RETRY_DELAY', '300'))  # 5 minutes
MIN_ACTION_DELAY = float(os.getenv('MIN_ACTION_DELAY', '3'))
MAX_ACTION_DELAY = float(os.getenv('MAX_ACTION_DELAY', '7'))
MOUSE_MOVE_STEPS = int(os.getenv('MOUSE_MOVE_STEPS', '10'))

# Browser Profile
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0'
TIMEZONE = 'Europe/London'
LOCALE = 'en-GB'
GEOLOCATION = {'latitude': 51.5074, 'longitude': -0.1278}  # London coordinates

# VFS Configuration
VFS_EMAIL = os.getenv("VFS_EMAIL")
VFS_PASSWORD = os.getenv("VFS_PASSWORD")
PLAYWRIGHT_STORAGE = os.getenv("PLAYWRIGHT_STORAGE", "./state.json")
EDGE_EXECUTABLE_PATH = os.getenv("EDGE_EXECUTABLE_PATH")

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0"))

# Database Configuration
DB_PATH = os.getenv("DB_PATH", "./registrations.db")

# Screenshot and Debug Configuration
SCREENSHOT_DIR = os.getenv("SCREENSHOT_DIR", "./screenshots")
DEBUG_HTML_DIR = os.getenv("DEBUG_HTML_DIR", "./debug_html")
EDGE_EXECUTABLE_PATH = os.getenv("EDGE_EXECUTABLE_PATH")  # Optional path to Edge browser
MAX_CONCURRENT_WORKERS = int(os.getenv("MAX_CONCURRENT_WORKERS", "3"))
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
