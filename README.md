# Pytest Playwright Test Automation Framework

Framework untuk automation testing menggunakan Pytest dan Playwright dengan struktur yang scalable dan maintainable.

## 📁 Struktur Folder

```
playwright-pytest-framework/
│
├── tests/                      # Folder utama untuk test cases
│   ├── __init__.py
│   ├── e2e/                   # End-to-end tests
│   │   ├── __init__.py
│   │   ├── test_login.py
│   │   └── test_checkout.py
│   ├── api/                   # API tests
│   │   ├── __init__.py
│   │   └── test_api_users.py
│   └── smoke/                 # Smoke tests
│       ├── __init__.py
│       └── test_smoke_critical.py
│
├── pages/                     # Page Object Model
│   ├── __init__.py
│   ├── base_page.py          # Base page class
│   ├── login_page.py
│   ├── home_page.py
│   └── product_page.py
│
├── utils/                     # Utility functions
│   ├── __init__.py
│   ├── config.py             # Configuration handler
│   ├── logger.py             # Logging utilities
│   ├── test_data.py          # Test data management
│   └── helpers.py            # Helper functions
│
├── fixtures/                  # Pytest fixtures
│   ├── __init__.py
│   └── browser_fixtures.py   # Browser-related fixtures
│
├── data/                      # Test data files
│   ├── test_users.json
│   ├── products.csv
│   └── api_endpoints.json
│
├── reports/                   # Test reports (generated)
│   ├── html/
│   ├── screenshots/
│   └── videos/
│
├── config/                    # Configuration files
│   ├── config.dev.json       # Development environment
│   ├── config.staging.json   # Staging environment
│   └── config.prod.json      # Production environment
│
├── requirements.txt           # Python dependencies
├── pytest.ini                 # Pytest configuration
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore file
├── conftest.py               # Global pytest fixtures
├── pyproject.toml            # Project configuration
└── README.md                 # Documentation
```

## 📦 Installation

### Prerequisites
- Python 3.8 atau lebih tinggi
- pip (Python package manager)

### Setup Steps

1. **Clone repository**
```bash
git clone <repository-url>
cd playwright-pytest-framework
```

2. **Buat virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Playwright browsers**
```bash
playwright install
# Atau install browser tertentu
playwright install chromium firefox webkit
```

5. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env dengan konfigurasi Anda
```

## 📝 File Konfigurasi

### requirements.txt
```txt
pytest==8.3.2
playwright==1.45.0
pytest-playwright==0.5.1
pytest-html==4.1.1
pytest-xdist==3.6.1
pytest-timeout==2.3.1
pytest-rerunfailures==14.0
allure-pytest==2.13.5
python-dotenv==1.0.1
faker==25.8.0
pandas==2.2.2
requests==2.32.3
jsonschema==4.23.0
```

### pytest.ini
```ini
[pytest]
# Konfigurasi dasar
minversion = 7.0
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

# Markers
markers =
    smoke: Smoke tests untuk fungsi kritial
    regression: Regression test suite lengkap
    e2e: End-to-end tests
    api: API tests
    ui: UI tests
    slow: Tests yang memakan waktu lama
    skip_prod: Skip di production environment

# Reporting
addopts = 
    -v
    --strict-markers
    --tb=short
    --maxfail=5
    --html=reports/html/report.html
    --self-contained-html
    --capture=no
    -p no:warnings

# Logging
log_cli = true
log_cli_level = INFO
log_cli_format = %(asctime)s [%(levelname)s] %(message)s
log_cli_date_format = %Y-%m-%d %H:%M:%S

# Timeout
timeout = 300
timeout_method = thread

# Parallel execution
workers = auto
```

### pyproject.toml
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-ra -q --strict-markers"

[tool.black]
line-length = 100
target-version = ['py38']

[tool.isort]
profile = "black"
line_length = 100

[tool.pylint]
max-line-length = 100
disable = ["C0111", "R0903"]
```

### conftest.py
```python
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
```

### .env.example
```env
# Environment
TEST_ENV=dev

# Browser Configuration
BROWSER=chromium
HEADLESS=false
SLOW_MO=0

# Application URLs
BASE_URL=https://example.com
API_BASE_URL=https://api.example.com

# Test Credentials
TEST_USER_EMAIL=test@example.com
TEST_USER_PASSWORD=Test123!

# API Keys
API_KEY=your-api-key-here

# Timeouts (in milliseconds)
DEFAULT_TIMEOUT=30000
NAVIGATION_TIMEOUT=60000

# Reporting
GENERATE_ALLURE_REPORT=true
SCREENSHOT_ON_FAILURE=true
VIDEO_ON_FAILURE=false

# Database (if needed)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=testdb
DB_USER=testuser
DB_PASSWORD=testpass
```

### .gitignore
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Test Reports
reports/
allure-results/
allure-report/
*.html
*.xml
*.log

# Screenshots & Videos
screenshots/
videos/
*.png
*.mp4

# Environment
.env
.env.local
.env.*.local

# OS
.DS_Store
Thumbs.db

# Pytest
.pytest_cache/
.coverage
htmlcov/

# Playwright
playwright-report/
test-results/
```

## 🧪 Contoh Test Files

### pages/base_page.py
```python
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
```

### pages/login_page.py
```python
from pages.base_page import BasePage
from playwright.sync_api import Page

class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        # Locators
        self.username_input = "#username"
        self.password_input = "#password"
        self.login_button = "button[type='submit']"
        self.error_message = ".error-message"
    
    def login(self, username: str, password: str):
        """Perform login"""
        self.fill(self.username_input, username)
        self.fill(self.password_input, password)
        self.click(self.login_button)
    
    def get_error_message(self) -> str:
        """Get error message text"""
        return self.get_text(self.error_message)
```

### tests/e2e/test_login.py
```python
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
```

### utils/config.py
```python
import json
import os
from pathlib import Path
from typing import Any

class Config:
    def __init__(self, config_path: Path):
        self.config = self._load_config(config_path)
        self._load_env_variables()
    
    def _load_config(self, path: Path) -> dict:
        """Load configuration from JSON file"""
        with open(path, 'r') as f:
            return json.load(f)
    
    def _load_env_variables(self):
        """Override config with environment variables"""
        for key in self.config:
            env_value = os.getenv(key.upper())
            if env_value:
                self.config[key] = env_value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
```

### utils/logger.py
```python
import logging
import sys
from pathlib import Path

class Logger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger configuration"""
        if not self.logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            
            # File handler
            log_dir = Path("reports/logs")
            log_dir.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_dir / "test.log")
            file_handler.setLevel(logging.DEBUG)
            
            # Formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            file_handler.setFormatter(formatter)
            
            self.logger.addHandler(console_handler)
            self.logger.addHandler(file_handler)
            self.logger.setLevel(logging.DEBUG)
    
    def get_logger(self):
        return self.logger
```

## 🚀 Running Tests

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/e2e/test_login.py
```

### Run tests with specific marker
```bash
# Run smoke tests
pytest -m smoke

# Run regression tests
pytest -m regression
```

### Run tests in parallel
```bash
# Auto-detect CPU cores
pytest -n auto

# Specify number of workers
pytest -n 4
```

### Run with specific browser
```bash
# Set via environment variable
BROWSER=firefox pytest

# Or in .env file
BROWSER=webkit
```

### Run with headed mode
```bash
HEADLESS=false pytest
```

### Generate HTML report
```bash
pytest --html=reports/html/report.html --self-contained-html
```

### Generate Allure report
```bash
# Run tests with allure
pytest --alluredir=allure-results

# Generate report
allure serve allure-results
```

## 📊 Test Reports

Framework ini mendukung beberapa jenis reporting:

1. **HTML Reports** - Simple HTML reports dengan pytest-html
2. **Allure Reports** - Interactive reports dengan charts dan timeline
3. **Screenshots** - Automatic screenshot on failure
4. **Videos** - Optional video recording untuk debugging

## 🏷️ Test Markers

- `@pytest.mark.smoke` - Critical functionality tests
- `@pytest.mark.regression` - Full regression suite
- `@pytest.mark.e2e` - End-to-end scenarios
- `@pytest.mark.api` - API tests
- `@pytest.mark.ui` - UI specific tests
- `@pytest.mark.slow` - Long-running tests
- `@pytest.mark.skip_prod` - Skip in production

## 🔧 Best Practices

1. **Page Object Model** - Gunakan POM untuk maintainability
2. **Data-Driven Testing** - Pisahkan test data dari test logic
3. **Fixtures** - Gunakan fixtures untuk reusable setup
4. **Markers** - Kategorikan tests dengan markers
5. **Parallel Execution** - Gunakan pytest-xdist untuk speed
6. **Reporting** - Generate comprehensive test reports
7. **Environment Config** - Separate configs untuk tiap environment
8. **Logging** - Implement proper logging untuk debugging
9. **Screenshots** - Capture screenshots on failure
10. **CI/CD Integration** - Design untuk easy CI/CD integration

## 🔄 CI/CD Integration

### GitHub Actions Example
```yaml
name: Playwright Tests
on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        playwright install
    - name: Run tests
      run: |
        pytest --html=report.html --self-contained-html
    - name: Upload report
      uses: actions/upload-artifact@v3
      if: always()
      with:
        name: playwright-report
        path: report.html
        retention-days: 30
```

## 📚 Additional Resources

- [Playwright Documentation](https://playwright.dev/python/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Page Object Model Pattern](https://martinfowler.com/bliki/PageObject.html)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.