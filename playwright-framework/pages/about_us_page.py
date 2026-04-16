from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger()


class AboutUsPage(BasePage):
    """About Us page automation for deep content and timeline verification"""

    ABOUT_US_LINK = "a:has-text('About Us')"
    PAGE_HEADING = "h1, h2, h3"
    FIRST_VISIBLE_SECTION = "section"
    JOURNEY_HEADING = "text=/journey/i"
    TIMELINE_YEARS = "span[data-journey-year='true'], .journey-year"
    TIMELINE_SECTION = "xpath=//span[@data-journey-year='true']/ancestor::section | //span[@data-journey-year='true']/ancestor::div[1]"

    def __init__(self, page):
        super().__init__(page)
        self.about_data = {}

    def navigate_to_about_us(self):
        logger.info("Navigating to the About Us page")
        try:
            if self.element_exists(self.ABOUT_US_LINK):
                self.highlight_element(self.ABOUT_US_LINK, color="#00ffcc", width="3px", background="rgba(0,255,204,0.16)")
                self.click(self.ABOUT_US_LINK)
                self.wait_for_load_state('networkidle')
                self.hard_wait(1)
                self.take_screenshot("about_us_navigation")
                return True
            logger.warning("About Us link not found")
            return False
        except Exception as e:
            logger.error(f"Error navigating to About Us: {str(e)}")
            return False

    def validate_about_us_loaded(self):
        logger.info("Validating About Us page load")
        heading = None
        try:
            if self.element_exists(self.JOURNEY_HEADING):
                heading = self.page.locator(self.JOURNEY_HEADING).first.inner_text().strip()
            else:
                if self.element_exists("text=About Us"):
                    heading = "About Us"
        except Exception:
            heading = None

        current_url = self.get_current_url()
        loaded = bool(current_url and ('about-us' in current_url or heading))

        logger.info(f"About Us URL: {current_url}")
        logger.info(f"About Us heading found: {heading}")

        return {
            "url": current_url,
            "heading": heading,
            "is_about_page": loaded
        }

    def get_intro_text_section(self):
        logger.info("Extracting first visible introduction section from About Us")
        intro_text = ""
        try:
            section_locator = self.page.locator(self.FIRST_VISIBLE_SECTION)
            for index in range(section_locator.count()):
                section = section_locator.nth(index)
                text = section.inner_text().strip()
                if len(text) > 80:
                    intro_text = text
                    section.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})")
                    self.highlight_element(section, color="#00ff99", width="3px", background="rgba(0,255,153,0.14)")
                    self.take_element_screenshot(section, f"about_us_intro_{index}")
                    logger.info(f"Intro section found at section index {index}")
                    break
        except Exception as e:
            logger.error(f"Error extracting intro section: {str(e)}")

        return intro_text

    def find_journey_section(self):
        logger.info("Locating journey section heading")
        section_text = ""
        try:
            if self.element_exists(self.JOURNEY_HEADING):
                journey_heading = self.page.locator(self.JOURNEY_HEADING).first
                section_text = journey_heading.inner_text().strip()
                self.highlight_element(self.JOURNEY_HEADING, color="#00ffff", width="3px", background="rgba(0,255,255,0.14)")
                self.take_element_screenshot(self.JOURNEY_HEADING, "about_us_journey_heading")
                logger.info(f"Journey heading located: {section_text}")
            else:
                # fallback to the first meaningful section containing year markers or the first large section
                year_section = self.page.locator(self.TIMELINE_YEARS)
                if year_section.count() > 0:
                    section_text = "About Us Journey Timeline"
                    self.highlight_elements(self.TIMELINE_YEARS, color="#00ffff", width="3px", background="rgba(0,255,255,0.12)")
                    self.take_screenshot("about_us_journey_timeline")
                    logger.info("Fallback journey section located using timeline year markers")
                else:
                    logger.warning("Journey heading not found and no fallback timeline section")
        except Exception as e:
            logger.error(f"Error locating journey section: {str(e)}")

        return section_text

    def extract_timeline_items(self):
        logger.info("Extracting timeline year items from About Us page")
        timeline_data = []
        try:
            cards = self.page.locator('.journey-card, [data-journey-card="true"]')
            count = cards.count()
            logger.info(f"Found {count} timeline cards")
            for idx in range(count):
                card = cards.nth(idx)
                year_locator = card.locator("span[data-journey-year='true'], .journey-year").first
                if not year_locator.count():
                    continue
                year_text = year_locator.inner_text().strip()
                card_lines = [line.strip() for line in card.inner_text().split('\n') if line.strip()]
                description = card_lines[1] if len(card_lines) > 1 else ''
                if description:
                    self.highlight_element(card, color="#00ff99", width="2px", background="rgba(0,255,153,0.12)")
                    card.evaluate("el => el.scrollIntoView({behavior:'smooth', block:'center'})")
                    self.take_element_screenshot(card, f"timeline_card_{year_text}")
                    path = self.get_element_path(card)
                    logger.info(f"Timeline item extracted: year={year_text}, description={description}")
                    logger.info(f"Timeline item location: {path}")
                else:
                    description = ' '.join(card_lines)
                    logger.warning(f"Timeline card for year {year_text} has no parsed description")

                timeline_data.append({
                    "year": year_text,
                    "description": description
                })
            if timeline_data:
                self.take_screenshot("about_us_timeline")
        except Exception as e:
            logger.error(f"Error extracting timeline items: {str(e)}")

        return timeline_data

    def validate_timeline_data(self, timeline_items):
        logger.info("Validating timeline data order and completeness")
        result = {
            "years_present": [],
            "duplicates": [],
            "chronological": True,
            "missing_description": []
        }

        try:
            seen = set()
            previous_year = None
            for item in timeline_items:
                year = item.get("year", "").strip()
                desc = item.get("description", "").strip()
                if not year:
                    continue
                if year in seen:
                    result["duplicates"].append(year)
                else:
                    seen.add(year)
                    result["years_present"].append(year)
                if desc == "":
                    result["missing_description"].append(year)
                try:
                    year_int = int(''.join([c for c in year if c.isdigit()]))
                    if previous_year is not None and year_int < previous_year:
                        result["chronological"] = False
                    previous_year = year_int
                except ValueError:
                    result["chronological"] = False
        except Exception as e:
            logger.error(f"Error validating timeline data: {str(e)}")
            result["chronological"] = False

        return result

    def capture_about_us_report(self):
        logger.info("Capturing About Us page summary data")
        self.about_data = {
            "page_info": self.validate_about_us_loaded(),
            "intro_text": self.get_intro_text_section(),
            "journey_heading": self.find_journey_section(),
            "timeline": self.extract_timeline_items()
        }
        self.about_data["timeline_validation"] = self.validate_timeline_data(self.about_data["timeline"])
        return self.about_data
