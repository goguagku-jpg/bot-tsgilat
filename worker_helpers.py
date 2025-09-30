from playwright.async_api import Page, BrowserContext
from config import VFS_EMAIL, VFS_PASSWORD, PLAYWRIGHT_STORAGE
import random
from utils import HumanBehavior

async def handle_login(page: Page, context: BrowserContext) -> None:
    """Handle login process with human-like behavior"""
    login_btn = await page.wait_for_selector("text=Login")
    await HumanBehavior.human_like_mouse_move(
        page,
        (await login_btn.bounding_box())["x"],
        (await login_btn.bounding_box())["y"]
    )
    await login_btn.click()
    
    # Fill login form
    email_input = await page.wait_for_selector("input[name='email']")
    await HumanBehavior.human_like_mouse_move(
        page,
        (await email_input.bounding_box())["x"],
        (await email_input.bounding_box())["y"]
    )
    await HumanBehavior.human_like_type(email_input, VFS_EMAIL)
    
    await HumanBehavior.random_delay()
    
    password_input = await page.wait_for_selector("input[name='password']")
    await HumanBehavior.human_like_mouse_move(
        page,
        (await password_input.bounding_box())["x"],
        (await password_input.bounding_box())["y"]
    )
    await HumanBehavior.human_like_type(password_input, VFS_PASSWORD)
    
    await HumanBehavior.random_delay()
    
    submit_btn = await page.wait_for_selector("button[type='submit']")
    await HumanBehavior.human_like_mouse_move(
        page,
        (await submit_btn.bounding_box())["x"],
        (await submit_btn.bounding_box())["y"]
    )
    await submit_btn.click()
    
    # Save successful login state
    await context.storage_state(path=PLAYWRIGHT_STORAGE)

async def fill_booking_form(page: Page, user: tuple):
    """Fill booking form with human-like behavior"""
    form_fields = {
        "passportNumber": user[6],
        "firstName": user[2],
        "lastName": user[3],
        "dateOfBirth": user[4],
        "nationality": user[5],
        "phone": user[8],
    }
    
    for field, value in form_fields.items():
        await HumanBehavior.random_delay()
        input_field = await page.wait_for_selector(f"input[name='{field}']")
        await HumanBehavior.human_like_mouse_move(
            page,
            (await input_field.bounding_box())["x"],
            (await input_field.bounding_box())["y"]
        )
        await HumanBehavior.human_like_type(input_field, value)
        
        # Random natural scroll
        await HumanBehavior.natural_scroll(page, random.randint(50, 100))