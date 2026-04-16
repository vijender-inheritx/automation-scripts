from pages.base_page import BasePage
from utils.data_extractor import DataExtractor
from utils.logger import get_logger

logger = get_logger()


class HeaderPage(BasePage):
    """Header component - Extract and validate header elements"""

    # ================= HEADER LOCATORS =================
    HEADER_CONTAINER = "header"
    TOP_BAR = ".top-bar, .topbar, .top-header, .header-top"
    LOGO = "header img[alt='InheritX logo'], header a img[alt='InheritX logo']"
    COMPANY_NAME = "header h1, header span[class*='logo'], header .brand, .site-logo"
    EMAIL_LINKS = "a[href^='mailto:']"
    SALES_LABEL = "text=Sales Inquiries"
    CAREER_LABEL = "text=Career Inquiries"
    ABOUT_US_LINK = "a:has-text('About Us'), nav a:has-text('About Us'), header a:has-text('About Us')"
    JOURNEY_HEADING = "xpath=//h1[contains(translate(., 'JOURNEY', 'journey'), 'journey')] | //h2[contains(translate(., 'JOURNEY', 'journey'), 'journey')] | //h3[contains(translate(., 'JOURNEY', 'journey'), 'journey')]"
    TIMELINE_YEARS = "span[data-journey-year='true'], .journey-year"

    def __init__(self, page):
        super().__init__(page)
        self.header_data = {}

    def validate_page_loaded(self):
        """Validate that page has loaded correctly"""
        logger.info("=" * 60)
        logger.info("VALIDATING PAGE LOAD")
        logger.info("=" * 60)

        page_url = self.get_current_url()
        page_title = self.get_title()

        logger.info(f"Page URL: {page_url}")
        logger.info(f"Page Title: {page_title}")

        return {
            "url": page_url,
            "title": page_title,
            "is_loaded": bool(page_title and page_url)
        }

    def get_header_container(self):
        """Get the header container, highlight it and capture evidence"""
        logger.info("Locating header container...")
        try:
            self.wait_for_element(self.HEADER_CONTAINER, timeout=10000)
            logger.info("Header found. Highlighting...")
            self.highlight_element(self.HEADER_CONTAINER, color="cyan", width="3px", background="rgba(0,255,255,0.15)")
            self.take_screenshot("header_container")
            return True
        except Exception as e:
            logger.error(f"Header not found: {str(e)}")
            return False

    def get_logo_metadata(self):
        """Extract logo dimensions, alt text and broken state"""
        logger.info("-" * 60)
        logger.info("EXTRACTING LOGO METADATA")
        logger.info("-" * 60)

        logo_data = {
            "alt": None,
            "width": 0,
            "height": 0,
            "visible": False,
            "broken": False
        }

        try:
            if self.element_exists(self.LOGO):
                self.highlight_element(self.LOGO, color="#00ff99", width="3px", background="rgba(0,255,153,0.12)")
                logo_data["alt"] = self.get_attribute(self.LOGO, "alt") or ""
                dimensions = self.get_element_dimensions(self.LOGO)
                logo_data.update(dimensions)
                logo_data["visible"] = self.is_visible(self.LOGO)
                logo_data["broken"] = self.is_element_broken(self.LOGO)
                logger.info(f"Logo metadata: {logo_data}")
                self.take_element_screenshot(self.LOGO, "logo_metadata")
            else:
                logger.warning("Logo element not found")
        except Exception as e:
            logger.error(f"Error extracting logo metadata: {str(e)}")

        return logo_data

    def get_top_contact_emails(self):
        """Extract structured contact email values from the header top bar"""
        logger.info("-" * 60)
        logger.info("EXTRACTING TOP HEADER CONTACT EMAILS")
        logger.info("-" * 60)

        emails = {
            "contact_email": "",
            "sales_email": "",
            "career_email": ""
        }

        try:
            if self.element_exists(self.TOP_BAR):
                self.highlight_element(self.TOP_BAR, color="cyan", width="2px", background="rgba(0,255,255,0.12)")
                self.hard_wait(0.3)
                mailto_links = self.page.locator(self.EMAIL_LINKS)
                for index in range(mailto_links.count()):
                    href = mailto_links.nth(index).get_attribute("href") or ""
                    email = href.replace("mailto:", "").strip()
                    if DataExtractor.validate_email(email):
                        if not emails["contact_email"]:
                            emails["contact_email"] = email
                        emails["sales_email"] = emails["sales_email"] or ""
                        emails["career_email"] = emails["career_email"] or ""
                if self.element_exists(self.SALES_LABEL):
                    logger.info("Sales inquiries label found")
                if self.element_exists(self.CAREER_LABEL):
                    logger.info("Career inquiries label found")
            else:
                logger.warning("Top header bar not found for extracting emails")

            logger.info(f"Top header emails: {emails}")
        except Exception as e:
            logger.error(f"Error extracting top header emails: {str(e)}")

        return emails

    def validate_header_emails(self, emails):
        """Validate structured top header emails"""
        logger.info("-" * 60)
        logger.info("VALIDATING HEADER EMAILS")
        logger.info("-" * 60)

        validation = {"contact_email": False, "sales_email": False, "career_email": False}

        for key, value in emails.items():
            if value and DataExtractor.validate_email(value):
                validation[key] = True
                logger.info(f"✓ {key} valid: {value}")
            else:
                logger.warning(f"✗ {key} invalid or missing: {value}")

        return validation

    def highlight_contact_elements(self):
        """Highlight all mailto links and labels in the header"""
        locators = [self.EMAIL_LINKS, self.SALES_LABEL, self.CAREER_LABEL]
        for locator in locators:
            try:
                self.highlight_element(locator, color="#00ff99", width="2px", background="rgba(0,255,153,0.1)")
            except Exception:
                continue
        self.take_screenshot("header_contact_highlights")

    def get_complete_header_data(self):
        """Get complete header data with company info and contact details"""
        logger.info("\n" + "=" * 60)
        logger.info("COMPLETE HEADER DATA EXTRACTION")
        logger.info("=" * 60)

        self.header_data = {
            "page_info": self.validate_page_loaded(),
            "company_info": self.extract_company_info(),
            "logo_info": self.get_logo_metadata(),
            "contact_emails": self.get_top_contact_emails()
        }

        self.header_data["contact_validation"] = self.validate_header_emails(self.header_data["contact_emails"])

        logger.info("\n" + "=" * 60)
        logger.info("HEADER DATA EXTRACTION COMPLETE")
        logger.info("=" * 60)

        return self.header_data
