from playwright.sync_api import Page
import time
import os
import logging
from utils.logger import get_logger

logger = get_logger()


class BasePage:

    def __init__(self, page: Page):
        self.page = page
        self.logger = logger

    # ================= NAVIGATION =================
    def open_url(self, url):
        self.logger.info(f"Opening URL: {url}")
        self.page.goto(url)
        self.page.wait_for_load_state('networkidle')
        self.logger.info(f"URL loaded successfully. Title: {self.page.title()}")

    def get_title(self):
        return self.page.title()

    def get_current_url(self):
        return self.page.url

    def refresh_page(self):
        self.logger.info("Refreshing page")
        self.page.reload()

    def go_back(self):
        self.logger.info("Going back to previous page")
        self.page.go_back()

    def go_forward(self):
        self.logger.info("Going forward to next page")
        self.page.go_forward()

    # ================= CLICK METHODS =================
    def click(self, locator):
        self.logger.info(f"Clicking on element: {locator}")
        locator_handle = self._resolve_locator(locator)
        locator_handle.first.click()

    def js_click(self, locator):
        self.logger.info(f"JavaScript clicking on element: {locator}")
        self.page.evaluate("document.querySelector('{}').click()".format(locator))

    def double_click(self, locator):
        self.logger.info(f"Double clicking on element: {locator}")
        self.page.locator(locator).dblclick()

    def right_click(self, locator):
        self.logger.info(f"Right clicking on element: {locator}")
        self.page.locator(locator).click(button="right")

    def click_nth(self, locator, index):
        """Click on nth element matching locator"""
        self.logger.info(f"Clicking on element #{index}: {locator}")
        self.page.locator(locator).nth(index).click()

    # ================= INPUT METHODS =================
    def enter_text(self, locator, text):
        self.logger.info(f"Entering text '{text}' in element: {locator}")
        self.page.locator(locator).fill(text)

    def clear_text(self, locator):
        self.logger.info(f"Clearing text from element: {locator}")
        self.page.locator(locator).fill("")

    def send_keys(self, locator, text):
        self.logger.info(f"Sending keys '{text}' to element: {locator}")
        self.page.locator(locator).type(text)

    # ================= WAIT METHODS =================
    def wait_for_element(self, locator, timeout=5000):
        self.logger.info(f"Waiting for element: {locator}")
        locator_handle = self._resolve_locator(locator)
        locator_handle.first.wait_for(timeout=timeout)

    def wait_for_visible(self, locator, timeout=5000):
        self.logger.info(f"Waiting for element to be visible: {locator}")
        locator_handle = self._resolve_locator(locator)
        locator_handle.first.wait_for(state="visible", timeout=timeout)

    def wait_for_hidden(self, locator, timeout=5000):
        self.logger.info(f"Waiting for element to be hidden: {locator}")
        locator_handle = self._resolve_locator(locator)
        locator_handle.first.wait_for(state="hidden", timeout=timeout)

    def wait_for_load_state(self, state="networkidle"):
        self.logger.info(f"Waiting for page load state: {state}")
        self.page.wait_for_load_state(state)

    def hard_wait(self, seconds):
        self.logger.info(f"Hard wait for {seconds} seconds")
        time.sleep(seconds)

    # ================= GET METHODS =================
    def get_text(self, locator):
        locator_handle = self._resolve_locator(locator)
        text = locator_handle.first.inner_text()
        self.logger.info(f"Got text from {locator}: {text}")
        return text

    def get_attribute(self, locator, attr):
        locator_handle = self._resolve_locator(locator)
        value = locator_handle.first.get_attribute(attr)
        self.logger.info(f"Got attribute '{attr}' from {locator}: {value}")
        return value

    def get_all_texts(self, locator):
        """Get all text contents from elements matching locator"""
        self.logger.info(f"Getting all text contents from: {locator}")
        locator_handle = self._resolve_locator(locator)
        return locator_handle.all_text_contents()

    def get_count(self, locator):
        """Get count of elements matching locator"""
        locator_handle = self._resolve_locator(locator)
        count = locator_handle.count()
        self.logger.info(f"Found {count} elements matching {locator}")
        return count

    def is_visible(self, locator):
        locator_handle = self._resolve_locator(locator)
        return locator_handle.first.is_visible()

    def is_enabled(self, locator):
        locator_handle = self._resolve_locator(locator)
        return locator_handle.first.is_enabled()

    def is_checked(self, locator):
        locator_handle = self._resolve_locator(locator)
        return locator_handle.first.is_checked()

    def element_exists(self, locator):
        """Check if element exists on page"""
        try:
            locator_handle = self._resolve_locator(locator)
            locator_handle.first.wait_for(state="attached", timeout=1000)
            return True
        except:
            return False

    # ================= SCREENSHOT METHODS =================
    def take_screenshot(self, name="screenshot.png"):
        """Take screenshot and save with timestamp"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{name.split('.')[0]}_{timestamp}.png"
        path = os.path.join(os.getcwd(), "screenshots", filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.page.screenshot(path=path)
        self.logger.info(f"Screenshot saved: {path}")
        return path

    def take_element_screenshot(self, locator, name="element"):
        """Take screenshot of specific element"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        path = os.path.join(os.getcwd(), "screenshots", filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        locator_handle = self._resolve_locator(locator)
        locator_handle.first.screenshot(path=path)
        self.logger.info(f"Element screenshot saved: {path}")
        return path

    def _resolve_locator(self, locator):
        if hasattr(locator, 'evaluate'):
            return locator
        return self.page.locator(locator)

    def highlight_element(self, locator, color="cyan", width="3px", background="rgba(0,255,255,0.12)"):
        """Highlight element using CSS with custom style"""
        self.logger.info(f"Highlighting element: {locator} with color={color}")
        try:
            locator_handle = self._resolve_locator(locator)
            locator_handle.first.evaluate(
                "(el, style) => { el.style.border = style.border; el.style.background = style.background; el.style.boxShadow = style.boxShadow; }",
                {
                    "border": f"{width} solid {color}",
                    "background": background,
                    "boxShadow": f"0 0 0 {width} {color}66"
                }
            )
        except Exception as e:
            self.logger.warning(f"Unable to highlight element {locator}: {str(e)}")

    def highlight_elements(self, locator, color="cyan", width="3px", background="rgba(0,255,255,0.12)"):
        """Highlight all matched elements using CSS"""
        self.logger.info(f"Highlighting elements: {locator} with color={color}")
        try:
            locator_handle = self._resolve_locator(locator)
            count = locator_handle.count()
            for idx in range(count):
                locator_handle.nth(idx).evaluate(
                    "(el, style) => { el.style.border = style.border; el.style.background = style.background; el.style.boxShadow = style.boxShadow; }",
                    {
                        "border": f"{width} solid {color}",
                        "background": background,
                        "boxShadow": f"0 0 0 {width} {color}66"
                    }
                )
        except Exception as e:
            self.logger.warning(f"Unable to highlight elements {locator}: {str(e)}")

    def highlight_and_screenshot(self, locator, name="highlighted"):
        """Highlight element and take screenshot"""
        self.highlight_element(locator)
        self.hard_wait(0.5)
        return self.take_element_screenshot(locator, name)

    def get_element_dimensions(self, locator):
        """Return width and height of an element"""
        self.logger.info(f"Getting dimensions for element: {locator}")
        try:
            dimensions = self.page.locator(locator).first.evaluate(
                "el => ({ width: el.naturalWidth || el.offsetWidth, height: el.naturalHeight || el.offsetHeight })"
            )
            self.logger.info(f"Dimensions: {dimensions}")
            return dimensions
        except Exception as e:
            self.logger.warning(f"Unable to get dimensions for {locator}: {str(e)}")
            return {"width": 0, "height": 0}

    def get_element_path(self, locator):
        """Return a DOM path for the element relative to the document"""
        try:
            locator_handle = self._resolve_locator(locator)
            return locator_handle.first.evaluate(
                "el => { const path=[]; while(el) { let name=el.nodeName.toLowerCase(); if(el.id) name += '#'+el.id; else if(el.className) name += '.'+Array.from(el.classList).filter(Boolean).join('.'); path.unshift(name); el=el.parentElement; } return path.join(' > '); }"
            )
        except Exception as e:
            self.logger.warning(f"Unable to compute element path for {locator}: {str(e)}")
            return ""

    def is_element_broken(self, locator):
        """Check whether an image element is broken"""
        self.logger.info(f"Checking if element is broken: {locator}")
        try:
            return self.page.locator(locator).first.evaluate(
                "el => el.tagName.toLowerCase() === 'img' ? (!el.complete || el.naturalWidth === 0 || el.naturalHeight === 0) : false"
            )
        except Exception as e:
            self.logger.warning(f"Unable to determine broken state for {locator}: {str(e)}")
            return False

    # ================= SCROLL METHODS =================
    def scroll_to_element(self, locator):
        """Scroll element into view"""
        self.logger.info(f"Scrolling to element: {locator}")
        self.page.locator(locator).scroll_into_view_if_needed()

    def scroll_to_bottom(self):
        """Scroll to bottom of page"""
        self.logger.info("Scrolling to bottom of page")
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    def scroll_to_top(self):
        """Scroll to top of page"""
        self.logger.info("Scrolling to top of page")
        self.page.evaluate("window.scrollTo(0, 0)")

    # ================= HOVER METHODS =================
    def hover(self, locator):
        """Hover over element"""
        self.logger.info(f"Hovering over element: {locator}")
        self.page.locator(locator).hover()

    def hover_and_wait(self, locator, wait_for_locator, timeout=2000):
        """Hover and wait for another element to appear"""
        self.hover(locator)
        self.wait_for_visible(wait_for_locator, timeout)

    # ================= DROPDOWN METHODS =================
    def select_by_text(self, locator, text):
        self.logger.info(f"Selecting '{text}' from dropdown: {locator}")
        self.page.locator(locator).select_option(label=text)

    def select_by_value(self, locator, value):
        self.logger.info(f"Selecting value '{value}' from dropdown: {locator}")
        self.page.locator(locator).select_option(value=value)

    def get_all_options(self, locator):
        """Get all option texts from dropdown"""
        self.logger.info(f"Getting all options from dropdown: {locator}")
        return self.page.locator(locator).locator("option").all_text_contents()

    # ================= ALERT METHODS =================
    def accept_alert(self):
        """Accept JavaScript alert"""
        self.logger.info("Accepting alert")
        self.page.on("dialog", lambda dialog: dialog.accept())

    def dismiss_alert(self):
        """Dismiss JavaScript alert"""
        self.logger.info("Dismissing alert")
        self.page.on("dialog", lambda dialog: dialog.dismiss())

    # ================= TEXT VALIDATION =================
    def verify_text_present(self, text):
        """Verify text is present on page"""
        try:
            self.page.get_by_text(text).wait_for(state="visible", timeout=2000)
            self.logger.info(f"Text '{text}' found on page")
            return True
        except:
            self.logger.warning(f"Text '{text}' NOT found on page")
            return False

    def verify_text_not_present(self, text):
        """Verify text is NOT present on page"""
        try:
            self.page.locator(f"text={text}").wait_for(state="hidden", timeout=1000)
            self.logger.info(f"Text '{text}' correctly not found on page")
            return True
        except:
            self.logger.warning(f"Text '{text}' found on page (should not be)")
            return False


def dismiss_alert(self):
    self.page.on("dialog", lambda dialog: dialog.dismiss())

def get_alert_text(self):
    message = []

    def handle_dialog(dialog):
        message.append(dialog.message)
        dialog.accept()

    self.page.on("dialog", handle_dialog)
    return message

# ================= FRAME METHODS =================

def switch_to_frame(self, frame_name):
    return self.page.frame(name=frame_name)

def switch_to_frame_by_url(self, url):
    return self.page.frame(url=url)

def switch_to_frame_by_index(self, index):
    return self.page.frames[index]

# ================= MOUSE ACTIONS =================

def hover(self, locator):
    self.page.locator(locator).hover()

def drag_and_drop(self, source, target):
    self.page.locator(source).drag_to(self.page.locator(target))

# ================= SCROLL METHODS =================

def scroll_to_element(self, locator):
    self.page.locator(locator).scroll_into_view_if_needed()

def scroll_to_bottom(self):
    self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

def scroll_to_top(self):
    self.page.evaluate("window.scrollTo(0, 0)")
    # ================= WINDOW / TAB HANDLING =================

def get_all_pages(self):
    return self.page.context.pages

def switch_to_new_tab(self):
    pages = self.page.context.pages
    return pages[-1]

def switch_to_tab_by_index(self, index):
    return self.page.context.pages[index]

def close_current_tab(self):
    self.page.close()

def get_current_url(self):
    return self.page.url

# ================= KEYBOARD ACTIONS =================

def press_key(self, key):
    self.page.keyboard.press(key)

def type_with_delay(self, locator, text, delay=100):
    self.page.locator(locator).type(text, delay=delay)

def press_enter(self, locator):
    self.page.locator(locator).press("Enter")

def press_tab(self, locator):
    self.page.locator(locator).press("Tab")

# ================= FILE UPLOAD / DOWNLOAD =================

def upload_file(self, locator, file_path):
    self.page.locator(locator).set_input_files(file_path)

def upload_multiple_files(self, locator, file_paths):
    self.page.locator(locator).set_input_files(file_paths)

def download_file(self, locator, save_path):
    with self.page.expect_download() as download_info:
        self.page.locator(locator).click()
    download = download_info.value
    download.save_as(save_path)

# ================= ADVANCED WAITS =================

def wait_for_url(self, url_part):
    self.page.wait_for_url(f"**{url_part}**")

def wait_for_load(self):
    self.page.wait_for_load_state("load")

def wait_for_network_idle(self):
    self.page.wait_for_load_state("networkidle")

# ================= RETRY LOGIC =================

def retry_click(self, locator, retries=3):
    for i in range(retries):
        try:
            self.page.locator(locator).click()
            return
        except Exception:
            if i == retries - 1:
                raise

def retry_fill(self, locator, text, retries=3):
    for i in range(retries):
        try:
            self.page.locator(locator).fill(text)
            return
        except Exception:
            if i == retries - 1:
                raise
            import logging
import json

# ================= LOGGING =================

def get_logger(self):
    logger = logging.getLogger("PlaywrightFramework")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

def log_info(self, message):
    self.get_logger().info(message)

def log_error(self, message):
    self.get_logger().error(message)

# ================= ASSERTIONS =================

def assert_text(self, locator, expected_text):
    actual = self.get_text(locator)
    assert actual == expected_text, f"Expected '{expected_text}' but got '{actual}'"

def assert_visible(self, locator):
    assert self.is_visible(locator), f"Element {locator} is not visible"

def assert_url_contains(self, text):
    assert text in self.page.url, f"URL does not contain {text}"

def assert_title_contains(self, text):
    assert text in self.get_title(), f"Title does not contain {text}"

# ================= SCREENSHOT ON FAILURE =================

def safe_click(self, locator, name="error.png"):
    try:
        self.click(locator)
    except Exception as e:
        self.take_screenshot(name)
        raise e

def safe_fill(self, locator, text, name="error.png"):
    try:
        self.fill(locator, text)
    except Exception as e:
        self.take_screenshot(name)
        raise e

# ================= JSON DATA HANDLING =================

def read_json(self, file_path):
    with open(file_path, "r") as file:
        return json.load(file)

def get_json_value(self, file_path, key):
    data = self.read_json(file_path)
    return data.get(key)

# ================= UTIL HELPERS =================

def get_page_source(self):
    return self.page.content()

def execute_js(self, script):
    return self.page.evaluate(script)
# ================= PAGE CLOSE / CLEANUP =================

def close_page(self):
    self.page.close()

def close_browser(self):
    self.page.context.browser.close()

def clear_cookies(self):
    self.page.context.clear_cookies()

# ================= STORAGE / SESSION =================

def clear_local_storage(self):
    self.page.evaluate("window.localStorage.clear()")

def clear_session_storage(self):
    self.page.evaluate("window.sessionStorage.clear()")

# ================= COOKIES =================

def get_cookies(self):
    return self.page.context.cookies()

def add_cookie(self, cookie_dict):
    self.page.context.add_cookies([cookie_dict])

# ================= ELEMENT COUNT / LIST =================

def get_elements_count(self, locator):
    return self.page.locator(locator).count()

def get_all_texts(self, locator):
    return self.page.locator(locator).all_text_contents()

# ================= URL / NAVIGATION VALIDATION =================

def wait_for_exact_url(self, url):
    self.page.wait_for_url(url)

def verify_url(self, expected_url):
    assert self.page.url == expected_url, f"Expected {expected_url}, got {self.page.url}"

# ================= TIME UTIL =================

def wait_until(self, condition_func, timeout=10):
    import time
    start = time.time()
    while time.time() - start < timeout:
        if condition_func():
            return True
        time.sleep(0.5)
    raise Exception("Condition not met within timeout")

# ================= GENERIC SAFE ACTION =================

def safe_action(self, action_func, screenshot_name="error.png"):
    try:
        action_func()
    except Exception as e:
        self.take_screenshot(screenshot_name)
        raise e