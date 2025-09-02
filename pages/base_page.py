from playwright.sync_api import Page, expect
from utils.logger import Logger

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.logger = Logger(self.__class__.__name__).get_logger()
    
    def navigate_to(self, url: str):
        """Navigate to URL"""
        self.logger.info(f"Navigating to: {url}")
        self.page.goto(url)
    
    def click(self, selector: str):
        """Click element"""
        self.logger.info(f"Clicking: {selector}")
        self.page.click(selector)
    
    def fill(self, selector: str, text: str):
        """Fill input field"""
        self.logger.info(f"Filling {selector} with text")
        self.page.fill(selector, text)
    
    def get_text(self, selector: str) -> str:
        """Get element text"""
        return self.page.text_content(selector)
    
    def wait_for_element(self, selector: str, state="visible"):
        """Wait for element"""
        self.page.wait_for_selector(selector, state=state)
    
    def take_screenshot(self, name: str):
        """Take screenshot"""
        self.page.screenshot(path=f"reports/screenshots/{name}.png")