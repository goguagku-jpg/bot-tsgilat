import os
import random
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from telegram import Bot
from playwright.async_api import Page
from config import (
    ADMIN_CHAT_ID, MIN_ACTION_DELAY, MAX_ACTION_DELAY,
    MOUSE_MOVE_STEPS, SCREENSHOT_DIR, DEBUG_HTML_DIR
)

class HumanBehavior:
    @staticmethod
    async def random_delay():
        """Add random delay between actions"""
        delay = random.uniform(MIN_ACTION_DELAY, MAX_ACTION_DELAY)
        await asyncio.sleep(delay)
    
    @staticmethod
    async def human_like_mouse_move(page: Page, x: int, y: int):
        """Simulate human-like mouse movement"""
        # Add slight randomness to coordinates
        target_x = x + random.randint(-5, 5)
        target_y = y + random.randint(-5, 5)
        
        # Move mouse in steps with slight randomness
        await page.mouse.move(
            target_x,
            target_y,
            steps=random.randint(MOUSE_MOVE_STEPS - 2, MOUSE_MOVE_STEPS + 2)
        )
    
    @staticmethod
    async def human_like_type(element: Any, text: str):
        """Simulate human-like typing with random delays"""
        for char in text:
            await element.type(char, delay=random.uniform(100, 300))
            await asyncio.sleep(random.uniform(0.1, 0.3))
    
    @staticmethod
    async def natural_scroll(page: Page, distance: int):
        """Simulate natural scrolling behavior"""
        steps = random.randint(5, 10)
        for i in range(steps):
            step = distance // steps
            await page.mouse.wheel(0, step)
            await asyncio.sleep(random.uniform(0.1, 0.3))

class SecurityCheck:
    @staticmethod
    async def check_security_measures(page: Page) -> Optional[str]:
        """Check for various security measures"""
        security_elements = {
            "CAPTCHA": [
                "iframe[src*='captcha']",
                "iframe[src*='recaptcha']",
                "#captcha",
                "text=/i am not a robot/i"
            ],
            "2FA": [
                "#two-factor",
                "text=/two factor/i",
                "text=/2fa/i"
            ],
            "Cloudflare": [
                "#challenge-form",
                "text=/checking your browser/i",
                "iframe[src*='cloudflare']"
            ],
            "Security Check": [
                "text=/security check/i",
                "text=/verify you are human/i"
            ]
        }
        
        for name, selectors in security_elements.items():
            for selector in selectors:
                try:
                    if await page.locator(selector).count() > 0:
                        return name
                except:
                    continue
        return None

async def notify_admin(message: str, bot_token: str):
    """Send notification to admin via Telegram"""
    try:
        bot = Bot(token=bot_token)
        await bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=f"🤖 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n{message}",
            disable_web_page_preview=True
        )
    except Exception as e:
        print(f"Failed to send admin notification: {e}")

def save_screenshot(page: Page, user_id: str, suffix: str = "error") -> str:
    """Save screenshot with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(SCREENSHOT_DIR) / f"user_{user_id}_{suffix}_{timestamp}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        page.screenshot(path=str(path))
        return str(path)
    except Exception as e:
        print(f"Failed to save screenshot: {e}")
        return ""

def save_html(page: Page, user_id: str, suffix: str = "error") -> str:
    """Save page HTML content with timestamp"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(DEBUG_HTML_DIR) / f"user_{user_id}_{suffix}_{timestamp}.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(page.content())
        return str(path)
    except Exception as e:
        print(f"Failed to save HTML: {e}")
        return ""
