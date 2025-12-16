# Playwright Testing Guide for Streamlit App

## 📋 Prerequisites

- Python 3.13 (or 3.10+)
- Virtual environment activated
- Streamlit app working (`streamlit_version.py`)

## 🚀 Installation

### 1. Install Playwright and pytest

```bash
pip install pytest playwright pytest-playwright
```

### 2. Install Playwright Browsers

```bash
playwright install
```

This will download Chromium, Firefox, and WebKit browsers.

### 3. Install Chromium only (faster)

```bash
playwright install chromium
```

## 🧪 Running Tests

### Run All Tests

```bash
pytest test_streamlit_app.py
```

### Run with Visible Browser (Headed Mode)

```bash
pytest test_streamlit_app.py --headed
```

### Run Specific Test

```bash
pytest test_streamlit_app.py::test_page_loads
```

### Run with Detailed Output

```bash
pytest test_streamlit_app.py -v
```

### Run Tests in Slow Motion (for debugging)

```bash
pytest test_streamlit_app.py --headed --slowmo 1000
```

### Run with Screenshots on Failure

```bash
pytest test_streamlit_app.py --screenshot on
```

### Run with Video Recording

```bash
pytest test_streamlit_app.py --video on
```

## 📊 Test Coverage

The test suite covers:

### ✅ Basic Functionality
- `test_page_loads` - Verifies app loads successfully
- `test_sidebar_present` - Checks sidebar elements
- `test_welcome_message` - Validates initial welcome message
- `test_chat_input_present` - Ensures chat input is functional

### ✅ Chat Interaction
- `test_send_message` - Tests sending a message and receiving response
- `test_sources_display` - Verifies source citations appear
- `test_clear_chat` - Tests chat history clearing
- `test_multiple_messages` - Tests conversation flow

### ✅ UI/UX
- `test_app_responsiveness` - Tests different screen sizes
- `test_error_handling` - Ensures graceful error handling
- `test_page_title` - Verifies page title

## 🔧 Configuration

### pytest.ini
Already configured with:
- Test discovery patterns
- Verbose output
- Custom markers for slow/integration tests

### Run Only Fast Tests
```bash
pytest test_streamlit_app.py -m "not slow"
```

## 🐛 Debugging

### Interactive Mode (Playwright Inspector)

```bash
PWDEBUG=1 pytest test_streamlit_app.py::test_send_message
```

This opens the Playwright Inspector for step-by-step debugging.

### Generate Test Code (Codegen)

```bash
playwright codegen http://localhost:8501
```

This opens a browser and records your actions as test code.

### View Trace

```bash
pytest test_streamlit_app.py --tracing on
```

Then view the trace:
```bash
playwright show-trace test-results/*/trace.zip
```

## 📝 Common Issues & Solutions

### Issue 1: "Connection refused" or "Timeout"

**Solution**: Make sure Streamlit app starts properly. The fixture waits 5 seconds, but you may need more:

```python
time.sleep(10)  # Increase wait time
```

### Issue 2: Tests fail on CI/CD

**Solution**: Use headless mode explicitly:
```bash
pytest test_streamlit_app.py --browser chromium --headed false
```

### Issue 3: Slow tests

**Solution**: 
- Reduce wait times for faster local testing
- Use `@pytest.mark.slow` for time-intensive tests
- Run specific tests instead of the full suite

### Issue 4: Vector database not initialized

**Solution**: Run ingestion before tests:
```bash
python3 ingestion.py
pytest test_streamlit_app.py
```

## 🚀 Advanced Usage

### Run Tests in Parallel

```bash
pip install pytest-xdist
pytest test_streamlit_app.py -n 4  # 4 workers
```

### Run with Different Browsers

```bash
# Chromium (default)
pytest test_streamlit_app.py --browser chromium

# Firefox
pytest test_streamlit_app.py --browser firefox

# WebKit (Safari)
pytest test_streamlit_app.py --browser webkit

# All browsers
pytest test_streamlit_app.py --browser chromium --browser firefox --browser webkit
```

### Generate HTML Report

```bash
pip install pytest-html
pytest test_streamlit_app.py --html=report.html --self-contained-html
```

### Run with Coverage

```bash
pip install pytest-cov
pytest test_streamlit_app.py --cov=streamlit_version --cov-report=html
```

## 📊 CI/CD Integration

### GitHub Actions Example

```yaml
name: Playwright Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest playwright pytest-playwright
          playwright install --with-deps chromium
      - name: Run tests
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: pytest test_streamlit_app.py --headed false
```

## 🎯 Best Practices

1. **Use fixtures** for setup/teardown (already implemented)
2. **Use explicit waits** instead of sleep when possible
3. **Test user workflows**, not just individual elements
4. **Keep tests independent** - each test should work alone
5. **Use meaningful test names** - describe what is being tested
6. **Clean up after tests** - fixture handles Streamlit process cleanup

## 📚 Writing New Tests

### Test Template

```python
def test_new_feature(page: Page, streamlit_app):
    """Test description."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Your test code here
    element = page.get_by_role("button", name="My Button")
    expect(element).to_be_visible()
```

### Common Locators

```python
# By role
page.get_by_role("button", name="Submit")

# By text
page.get_by_text("Welcome")

# By placeholder
page.get_by_placeholder("Enter text...")

# By CSS
page.locator(".my-class")

# By XPath
page.locator("//div[@id='myid']")
```

## 🔍 Useful Commands

### List Available Browsers
```bash
playwright install --help
```

### Clear Browser Cache
```bash
playwright install --force
```

### Update Playwright
```bash
pip install --upgrade playwright
playwright install
```

## 📖 Resources

- [Playwright Python Docs](https://playwright.dev/python/)
- [pytest-playwright Plugin](https://github.com/microsoft/playwright-pytest)
- [Streamlit Testing Guide](https://docs.streamlit.io/develop/api-reference/testing)

---

**Happy Testing! 🎉**
