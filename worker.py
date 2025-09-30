import asyncio
import logging
import os
from datetime import datetime
from typing import Optional, Tuple, TypedDict, Dict, Literal, cast
from playwright.async_api import (
    async_playwright, Browser, BrowserContext, Page,
    Geolocation
)
import db
from config import (
    PLAYWRIGHT_STORAGE, TELEGRAM_BOT_TOKEN, ADMIN_CHAT_ID,
    USER_AGENT, TIMEZONE, LOCALE
)
from utils import notify_admin, save_screenshot, save_html, HumanBehavior, SecurityCheck
from worker_helpers import handle_login, fill_booking_form

# Configuration with proper typing
config_headless = True  # You can adjust based on environment
config_max_workers = 3  # Adjust based on your needs
config_retry_delay = 10  # seconds between retries

# Custom type definitions
class GeoLocationDict(TypedDict):
    """Type definition for geolocation dictionary"""
    latitude: float
    longitude: float
    accuracy: Optional[float]

# Default geolocation for the browser
BROWSER_GEOLOCATION: Dict[str, float] = {
    "latitude": 48.8566,  # Paris
    "longitude": 2.3522,
    "accuracy": 100
}

# Type definitions for better type checking
User = Tuple[int, str, str, str, str, str, str]  # user_id, name, phone, email, country, city, passport
Status = Literal["registered", "error", "pending"]
ErrorType = Literal["error"]

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Constants
MAX_CONCURRENT_WORKERS = int(os.getenv('MAX_CONCURRENT_WORKERS', '3'))
HEADLESS = os.getenv('HEADLESS', 'true').lower() == 'true'
RETRY_DELAY = 10  # seconds between retries
MIN_ACTION_DELAY = 1.5  # minimum delay between actions
MAX_ACTION_DELAY = 3.5  # maximum delay between actions

async def setup_browser() -> Browser:
    """Initialize browser with optimized settings"""
    pw = await async_playwright().start()
    return await pw.chromium.launch(
        channel="msedge",
        headless=config_headless,
        args=[
            '--disable-dev-shm-usage',
            '--disable-blink-features=AutomationControlled',
            '--disable-infobars',
        ]
    )

async def setup_context(browser: Browser) -> BrowserContext:
    """Create and configure browser context"""
    if TELEGRAM_BOT_TOKEN is None:
        raise ValueError("TELEGRAM_BOT_TOKEN is not set")

    context = await browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent=USER_AGENT or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) EdgeChrome/120.0.0.0",
        locale=LOCALE or "en-US",
        timezone_id=TIMEZONE or "Europe/Paris",
        geolocation=BROWSER_GEOLOCATION,  # type: ignore
        permissions=['geolocation']
    )
    
    # Load stored auth state if exists
    if os.path.exists(PLAYWRIGHT_STORAGE or ""):
        await context.storage_state(path=PLAYWRIGHT_STORAGE)
        
    return context

async def init_login():
    """Initial login helper to save authentication state"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel='msedge', headless=False)
        context = await setup_context(browser)
        page = await context.new_page()
        
        logger.info("Opening VFS login page for manual authentication...")
        await page.goto("https://visa.vfsglobal.com/")
        input("Please log in manually and press Enter when done...")
        
        await context.storage_state(path=PLAYWRIGHT_STORAGE)
        logger.info(f"Auth state saved to {PLAYWRIGHT_STORAGE}")

async def process_user(user: User, context: BrowserContext) -> None:
    """Process a single user's appointment booking"""
    if TELEGRAM_BOT_TOKEN is None:
        raise ValueError("TELEGRAM_BOT_TOKEN is not set")

    user_id: int = user[0]  # First element is always user_id
    user_id_str: str = str(user_id)  # Convert to string for logging/saving
    page = await context.new_page()
    
    try:
        # Configure page to block unnecessary resources
        await page.route("**/*", lambda route: route.continue_() 
            if route.request.resource_type in ["document", "script"]
            else route.abort())
        
        logger.info(f"Processing user {user_id}")
        await HumanBehavior.random_delay()
        await page.goto("https://visa.vfsglobal.com/")
        
        # Check security measures
        if security_issue := await SecurityCheck.check_security_measures(page):
            raise Exception(f"{security_issue} detected - Manual intervention required")

        # Handle login if needed
        if await page.locator("text=Login").count() > 0:
            await handle_login(page, context)
        
        # Fill booking form with proper type hints
        await fill_booking_form(page, user)
        
        # Success case
        ref = f"REF{datetime.now().strftime('%Y%m%d%H%M%S')}"
        db.update_status(
            user_id=user_id, 
            status=cast(Status, "registered"), 
            status_msg="Appointment booked", 
            application_reference=ref
        )
        
        if TELEGRAM_BOT_TOKEN:
            await notify_admin(
                f"✅ Appointment booked successfully!\nUser: {user_id}\nReference: {ref}",
                TELEGRAM_BOT_TOKEN
            )
        
    except Exception as e:
        error_msg = str(e)
        db.update_status(
            user_id=user_id,
            status=cast(Status, "error"),
            status_msg=error_msg
        )
        
        # Save debugging info with string user_id
        ss_path = save_screenshot(page, user_id_str, cast(ErrorType, "error"))
        html_path = save_html(page, user_id_str, cast(ErrorType, "error"))
        
        if TELEGRAM_BOT_TOKEN:
            await notify_admin(
                f"❌ Error processing user {user_id}:\n{error_msg}\n"
                f"Screenshot: {ss_path}\nHTML: {html_path}",
                TELEGRAM_BOT_TOKEN
            )
    
    finally:
        await page.close()

async def worker_loop():
    """Main worker loop"""
    browser = await setup_browser()
    context = await setup_context(browser)
    
    try:
        while True:
            if user := db.take_pending():
                await process_user(user, context)
            else:
                await asyncio.sleep(config_retry_delay)
    finally:
        await context.close()
        await browser.close()

if __name__ == "__main__":
    import sys
    if "--init-login" in sys.argv:
        asyncio.run(init_login())
    else:
        asyncio.run(worker_loop())
