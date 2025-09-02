import pytest
import json
import os
from pathlib import Path
from playwright.sync_api import Playwright, Browser, BrowserContext, Page
from typing import Generator
from utils.config import Config
from utils.logger import Logger

# Initialize logger
logger = Logger(__name__).get_logger()

# Root directory
ROOT_DIR = Path(__file__).parent

@pytest.fixture(scope="session")
def config():
    """Load configuration based on environment"""
    env = os.getenv("TEST_ENV", "dev")
    config_path = ROOT_DIR / f"config/config.{env}.json"
    return Config(config_path)

@pytest.fixture(scope="session")
def browser_context_args(config):
    """Browser context arguments"""
    return {
        "viewport": {"width": 1920, "height": 1080},
        "ignore_https_errors": True,
        "user_agent": config.get("user_agent", None)
    }

@pytest.fixture(scope="session")
def browser_type(playwright: Playwright, config):
    """Get browser type"""
    browser_name = config.get("browser", "chromium")
    if browser_name == "firefox":
        return playwright.firefox
    elif browser_name == "webkit":
        return playwright.webkit
    return playwright.chromium

@pytest.fixture(scope="session")
def browser(browser_type, config) -> Generator[Browser, None, None]:
    """Browser fixture"""
    browser = browser_type.launch(
        headless=config.get("headless", False),
        slow_mo=config.get("slow_mo", 0)
    )
    yield browser
    browser.close()

@pytest.fixture(scope="function")
def context(browser: Browser, browser_context_args) -> Generator[BrowserContext, None, None]:
    """Browser context fixture"""
    context = browser.new_context(**browser_context_args)
    context.set_default_timeout(30000)
    yield context
    context.close()

@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Page fixture"""
    page = context.new_page()
    yield page
    page.close()

@pytest.fixture(autouse=True)
def screenshot_on_failure(request, page: Page):
    """Take screenshot on test failure"""
    yield
    if request.node.rep_call.failed:
        screenshot_dir = ROOT_DIR / "reports/screenshots"
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        screenshot_path = screenshot_dir / f"{request.node.name}.png"
        page.screenshot(path=str(screenshot_path))
        logger.info(f"Screenshot saved: {screenshot_path}")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Make test result available to fixtures"""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)