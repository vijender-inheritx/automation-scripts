from pages.base_page import BasePage
from pages.locators.login_locators import LoginLocators


class LoginPage(BasePage):

    def navigate_to_about_us(self):
        self.click(LoginLocators.ABOUT_US_LINK)
        self.page.wait_for_load_state('networkidle')
        return self.get_title()
  