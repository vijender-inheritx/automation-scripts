from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger()


class NavigationPage(BasePage):
    """Navigation component - Dynamic menu handling and navigation"""

    # ================= NAVIGATION LOCATORS =================
    NAV_CONTAINER = "nav, header nav, .navbar, [class*='menu']"
    MENU_ITEMS = "nav a, nav button, header a, .menu a, [class*='navbar'] a"
    DROPDOWN_TRIGGER = "[class*='dropdown'], li:has(ul), li:has(.submenu)"
    SUBMENU_ITEMS = "ul li a, .submenu a, [class*='submenu'] a"

    def __init__(self, page):
        super().__init__(page)
        self.menu_structure = {}
        self.navigation_results = []

    def capture_all_menu_items(self):
        """Dynamically capture all top-level menu items"""
        logger.info("=" * 60)
        logger.info("CAPTURING MENU ITEMS")
        logger.info("=" * 60)

        try:
            # Get all visible menu items
            menu_items = self.get_all_texts(self.MENU_ITEMS)
            # Clean up empty items
            menu_items = [item.strip() for item in menu_items if item.strip() and len(item.strip()) > 1]
            # Remove duplicates while preserving order
            seen = set()
            unique_items = []
            for item in menu_items:
                if item not in seen:
                    seen.add(item)
                    unique_items.append(item)

            logger.info(f"Found {len(unique_items)} menu items")
            for idx, item in enumerate(unique_items, 1):
                logger.info(f"  {idx}. {item}")

            return unique_items

        except Exception as e:
            logger.error(f"Error capturing menu items: {str(e)}")
            return []

    def identify_dropdowns(self):
        """Identify which menu items have dropdowns"""
        logger.info("-" * 60)
        logger.info("IDENTIFYING DROPDOWN MENUS")
        logger.info("-" * 60)

        dropdowns = []

        try:
            # Check each menu item for submenus
            menu_items_count = self.get_count(self.MENU_ITEMS)
            
            for idx in range(menu_items_count):
                try:
                    # Get the menu item text
                    menu_item = self.page.locator(self.MENU_ITEMS).nth(idx)
                    item_text = menu_item.inner_text().strip()

                    if not item_text or len(item_text) < 2:
                        continue

                    # Try to hover and check for submenu
                    menu_item.hover()
                    self.hard_wait(0.5)

                    # Check if submenu appears
                    submenu_locator = f"{self.MENU_ITEMS}:nth-child({idx + 1}) ~ ul, {self.MENU_ITEMS}:nth-child({idx + 1}) [class*='submenu']"

                    if self.element_exists(submenu_locator) or self.element_exists(f"{self.MENU_ITEMS}:nth-child({idx + 1}) ul"):
                        logger.info(f"  ✓ Dropdown found: {item_text}")
                        dropdowns.append({
                            "name": item_text,
                            "index": idx,
                            "has_submenu": True
                        })
                    else:
                        logger.info(f"  - Regular item: {item_text}")

                except Exception as e:
                    logger.warning(f"Error checking item {idx}: {str(e)}")
                    continue

            logger.info(f"Total dropdown menus: {len(dropdowns)}")
            return dropdowns

        except Exception as e:
            logger.error(f"Error identifying dropdowns: {str(e)}")
            return []

    def navigate_to_section(self, section_name):
        """Navigate to a specific section by clicking menu item"""
        logger.info("-" * 60)
        logger.info(f"NAVIGATING TO: {section_name}")
        logger.info("-" * 60)

        nav_result = {
            "section": section_name,
            "success": False,
            "url_before": self.get_current_url(),
            "url_after": None,
            "page_title": None,
            "error": None
        }

        try:
            # Try to find and click the section link
            section_locator = f"text='{section_name}'"
            
            # Try exact text match first
            if self.element_exists(f"text={section_name}"):
                logger.info(f"Clicking on: {section_name}")
                self.click(f"text={section_name}")
            else:
                # Try partial match
                logger.info(f"Attempting partial match for: {section_name}")
                self.click(f"text={section_name}")

            # Wait for navigation
            self.wait_for_load_state('networkidle')
            self.hard_wait(1)

            nav_result["url_after"] = self.get_current_url()
            nav_result["page_title"] = self.get_title()

            # Check if URL changed
            if nav_result["url_before"] != nav_result["url_after"]:
                logger.info(f"✓ Successfully navigated to {section_name}")
                logger.info(f"  New URL: {nav_result['url_after']}")
                logger.info(f"  Page Title: {nav_result['page_title']}")
                nav_result["success"] = True
                self.take_screenshot(f"{section_name}")
            else:
                logger.warning(f"URL did not change for {section_name}")
                nav_result["error"] = "URL did not change"

        except Exception as e:
            logger.error(f"Error navigating to {section_name}: {str(e)}")
            nav_result["error"] = str(e)
            nav_result["url_after"] = self.get_current_url()
            nav_result["page_title"] = self.get_title()

        return nav_result

    def navigate_all_sections(self, sections):
        """Navigate through all specified sections"""
        logger.info("\n" + "=" * 60)
        logger.info("NAVIGATING ALL SECTIONS")
        logger.info("=" * 60)

        self.navigation_results = []

        for section in sections:
            result = self.navigate_to_section(section)
            self.navigation_results.append(result)

            # Return to home after each navigation
            logger.info(f"Returning to home...")
            self.go_back()
            self.wait_for_load_state('networkidle')
            self.hard_wait(0.5)

        logger.info("\n" + "=" * 60)
        logger.info("NAVIGATION SUMMARY")
        logger.info("=" * 60)

        successful = sum(1 for r in self.navigation_results if r["success"])
        logger.info(f"Total sections: {len(self.navigation_results)}")
        logger.info(f"Successful: {successful}")
        logger.info(f"Failed: {len(self.navigation_results) - successful}")

        return self.navigation_results

    def get_navigation_summary(self):
        """Get summary of navigation results"""
        logger.info("\nNAVIGATION RESULTS SUMMARY:")
        logger.info("-" * 60)

        for idx, result in enumerate(self.navigation_results, 1):
            status = "✓ SUCCESS" if result["success"] else "✗ FAILED"
            logger.info(f"{idx}. {result['section']}: {status}")
            if not result["success"]:
                logger.info(f"   Error: {result['error']}")
            else:
                logger.info(f"   URL: {result['url_after']}")

        return self.navigation_results

    def validate_navigation_structure(self):
        """Validate the overall navigation structure"""
        logger.info("\nVALIDATING NAVIGATION STRUCTURE:")
        logger.info("-" * 60)

        validation = {
            "has_navigation": self.element_exists(self.NAV_CONTAINER),
            "menu_items_count": self.get_count(self.MENU_ITEMS),
            "dropdown_count": len(self.identify_dropdowns()),
            "all_accessible": all(r["success"] for r in self.navigation_results)
        }

        logger.info(f"Navigation container exists: {validation['has_navigation']}")
        logger.info(f"Menu items: {validation['menu_items_count']}")
        logger.info(f"Dropdowns: {validation['dropdown_count']}")
        logger.info(f"All sections accessible: {validation['all_accessible']}")

        return validation
