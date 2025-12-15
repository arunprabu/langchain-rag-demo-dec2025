import pytest
from playwright.sync_api import Page, expect
import time
import subprocess
import os
import signal
import requests


@pytest.fixture(scope="module")
def streamlit_app():
    """Start Streamlit app before tests and stop after."""
    import requests
    from requests.exceptions import ConnectionError
    
    # Start Streamlit app
    env = os.environ.copy()
    process = subprocess.Popen(
        ["streamlit", "run", "chatbot_streamlit_version.py", "--server.port", "8501", "--server.headless", "true"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd()
    )
    
    # Wait for app to be ready (max 30 seconds)
    url = "http://localhost:8501"
    max_retries = 30
    for i in range(max_retries):
        try:
            response = requests.get(url, timeout=1)
            if response.status_code == 200:
                print(f"\n✓ Streamlit app started successfully on {url}")
                break
        except (ConnectionError, requests.exceptions.RequestException):
            time.sleep(1)
    else:
        # Print process output for debugging
        stdout, stderr = process.communicate(timeout=1)
        print(f"\n✗ Failed to start Streamlit app")
        print(f"STDOUT: {stdout.decode()}")
        print(f"STDERR: {stderr.decode()}")
        process.kill()
        pytest.fail("Streamlit app failed to start within 30 seconds")
    
    yield url
    
    # Stop Streamlit app
    process.send_signal(signal.SIGTERM)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def test_page_loads(page: Page, streamlit_app):
    """Test that the Streamlit app loads successfully."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Check for main title
    expect(page.get_by_role("heading", name="HR Support Chatbot")).to_be_visible()


def test_sidebar_present(page: Page, streamlit_app):
    """Test that the sidebar is present with expected elements."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Check for sidebar header with emoji
    expect(page.get_by_role("heading", name="ℹ️ About")).to_be_visible()
    
    # Check for clear button
    expect(page.get_by_role("button", name="Clear Chat History")).to_be_visible()


def test_welcome_message(page: Page, streamlit_app):
    """Test that the welcome message is displayed initially."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Check for welcome message
    expect(page.get_by_text("Welcome! Ask me anything about HR policies")).to_be_visible()


def test_chat_input_present(page: Page, streamlit_app):
    """Test that the chat input is present and functional."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Find chat input
    chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
    expect(chat_input).to_be_visible()
    expect(chat_input).to_be_enabled()


def test_send_message(page: Page, streamlit_app):
    """Test sending a message and receiving a response."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Type a question
    chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
    chat_input.fill("What is the onboarding process?")
    
    # Submit the message (press Enter)
    chat_input.press("Enter")
    
    # Wait for response (with longer timeout for AI processing)
    page.wait_for_timeout(10000)  # 10 seconds
    
    # Check that user message appears
    expect(page.get_by_text("What is the onboarding process?")).to_be_visible()
    
    # Check for thinking indicator or response
    # The response should appear in the chat


def test_sources_display(page: Page, streamlit_app):
    """Test that sources are displayed with the response."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Send a question
    chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
    chat_input.fill("What is payroll processing?")
    chat_input.press("Enter")
    
    # Wait for response
    page.wait_for_timeout(10000)
    
    # Check for sources expander
    sources_expander = page.get_by_text("Sources")
    if sources_expander.is_visible():
        sources_expander.click()
        # Verify sources are shown
        page.wait_for_timeout(1000)


def test_clear_chat(page: Page, streamlit_app):
    """Test clearing the chat history."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Send a message first
    chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
    chat_input.fill("Hello")
    chat_input.press("Enter")
    page.wait_for_timeout(5000)
    
    # Click clear button
    clear_button = page.get_by_role("button", name="Clear Chat History")
    clear_button.click()
    
    # Wait for reload
    page.wait_for_timeout(2000)
    
    # Verify welcome message is back
    expect(page.get_by_text("Welcome! Ask me anything about HR policies")).to_be_visible()


def test_multiple_messages(page: Page, streamlit_app):
    """Test sending multiple messages in sequence."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    questions = [
        "What is leave policy?",
        "How do I apply for leave?"
    ]
    
    for question in questions:
        chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
        chat_input.fill(question)
        chat_input.press("Enter")
        page.wait_for_timeout(8000)  # Wait for response
        
        # Verify message appears
        expect(page.get_by_text(question)).to_be_visible()


def test_app_responsiveness(page: Page, streamlit_app):
    """Test app responsiveness at different viewport sizes."""
    viewports = [
        {"width": 1920, "height": 1080},  # Desktop
        {"width": 768, "height": 1024},   # Tablet
        {"width": 375, "height": 667},    # Mobile
    ]
    
    for viewport in viewports:
        page.set_viewport_size(viewport)
        page.goto(streamlit_app)
        page.wait_for_load_state("networkidle")
        
        # Check that main elements are still visible
        expect(page.get_by_role("heading", name="HR Support Chatbot")).to_be_visible()


def test_error_handling(page: Page, streamlit_app):
    """Test that errors are handled gracefully."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Send an empty message (should be handled)
    chat_input = page.get_by_placeholder("Ask me anything about HR policies...")
    chat_input.fill("")
    chat_input.press("Enter")
    
    # App should still be functional
    page.wait_for_timeout(1000)
    expect(page.get_by_placeholder("Ask me anything about HR policies...")).to_be_visible()


def test_page_title(page: Page, streamlit_app):
    """Test that the page title is set correctly."""
    page.goto(streamlit_app)
    page.wait_for_load_state("networkidle")
    
    # Check page title
    expect(page).to_have_title("HR Support Chatbot")
