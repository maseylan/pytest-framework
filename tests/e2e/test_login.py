import pytest
from pages.login_page import LoginPage
from playwright.sync_api import Page, expect

class TestLogin:
    @pytest.mark.smoke
    def test_successful_login(self, page: Page, config):
        """Test successful login"""
        login_page = LoginPage(page)
        login_page.navigate_to(config.get("base_url") + "/login")
        
        login_page.login(
            username=config.get("test_user_email"),
            password=config.get("test_user_password")
        )
        
        # Assert login success
        expect(page).to_have_url(config.get("base_url") + "/dashboard")
    
    @pytest.mark.parametrize("username,password,error_message", [
        ("", "", "Username is required"),
        ("invalid@email.com", "wrong", "Invalid credentials"),
        ("test@test.com", "", "Password is required")
    ])
    def test_invalid_login(self, page: Page, config, username, password, error_message):
        """Test invalid login scenarios"""
        login_page = LoginPage(page)
        login_page.navigate_to(config.get("base_url") + "/login")
        
        login_page.login(username, password)
        
        actual_error = login_page.get_error_message()
        assert error_message in actual_error