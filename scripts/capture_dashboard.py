"""Capture actual live demo dashboard: pip install playwright; playwright install chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":1280,"height":920},device_scale_factor=1)
    page.goto(os.getenv("BASE_URL","http://127.0.0.1:8000"))
    page.locator("#token").fill(os.environ["SUPPORT_TOKEN"])
    page.locator("#refresh").click()
    page.wait_for_function("document.querySelector('#notice').textContent.includes('Connected')")
    page.locator("#token").fill("")
    page.screenshot(path=str(Path(__file__).resolve().parents[1]/"docs"/"dashboard.png"),full_page=True)
    browser.close()
