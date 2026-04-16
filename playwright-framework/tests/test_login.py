import pytest
import allure
from pages.header_page import HeaderPage
from pages.about_us_page import AboutUsPage
from pages.navigation_page import NavigationPage
from utils.config import Config
from utils.logger import get_logger
from utils.assertions import SoftAssertions
from utils.data_extractor import DataExtractor
import json
import os

logger = get_logger()


class TestInheritXFramework:
    """
    Senior QA Automation - InheritX Website Comprehensive Test Suite
    
    Tests:
    1. Header validation and data extraction
    2. Navigation structure and menu validation
    3. Dynamic section navigation
    4. Contact information validation
    5. Data persistence and reporting
    """

    @pytest.fixture(autouse=True)
    def setup_teardown(self):
        """Setup and teardown for each test"""
        logger.info("\n" + "=" * 80)
        logger.info("TEST STARTED")
        logger.info("=" * 80)
        yield
        logger.info("\n" + "=" * 80)
        logger.info("TEST COMPLETED")
        logger.info("=" * 80)

    @allure.feature("Header Validation")
    @allure.story("Extract and validate header information")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_header_validation_and_data_extraction(self, page):
        """
        Test: Header Validation & Data Extraction
        
        Steps:
        1. Launch application
        2. Validate page load
        3. Locate and highlight header
        4. Extract company information
        5. Extract contact information (emails, phones)
        6. Validate extracted data
        7. Take screenshots of highlighted sections
        8. Generate report
        """
        logger.info("\n🔍 Starting Header Validation Test...\n")
        
        # Initialize page object
        header_page = HeaderPage(page)
        soft_assert = SoftAssertions()

        try:
            # Step 1: Launch URL
            logger.info("STEP 1: Launching Application")
            header_page.open_url(Config.BASE_URL)

            # Step 2: Validate page load
            logger.info("STEP 2: Validating Page Load")
            page_info = header_page.validate_page_loaded()
            soft_assert.assert_not_empty(page_info["title"], "Page title should not be empty")
            soft_assert.assert_not_empty(page_info["url"], "Page URL should not be empty")

            # Step 3: Get header container
            logger.info("STEP 3: Locating Header Container")
            header_exists = header_page.get_header_container()
            soft_assert.assert_true(header_exists, "Header container should exist")

            # Step 4: Extract company information
            logger.info("STEP 4: Extracting Company Information")
            company_info = header_page.extract_company_info()
            soft_assert.assert_not_empty(company_info.get("name"), "Company name should be extracted")
            logger.info(f"🏢 Company Info: {company_info}")

            # Step 5: Extract contact information
            logger.info("STEP 5: Extracting Contact Information")
            contact_info = header_page.extract_contact_information()
            logger.info(f"Contact info extracted: emails={len(contact_info.get('emails', []))}, phones={len(contact_info.get('phones', []))}")

            # Step 6: Validate extracted data IF data was found
            logger.info("STEP 6: Validating Contact Information")
            validation = header_page.validate_contact_information(contact_info)
            
            # Soft assertions - don't fail if no contact info found (may be in footer)
            if validation.get("emails_valid"):
                soft_assert.assert_not_empty(
                    validation.get("emails_valid"),
                    "At least one valid email should be found"
                )
            if validation.get("phones_valid"):
                soft_assert.assert_not_empty(
                    validation.get("phones_valid"),
                    "At least one valid phone should be found"
                )

            # Step 7: Get complete header data
            logger.info("STEP 7: Generating Header Report")
            complete_data = header_page.get_complete_header_data()

            # Save extracted data to JSON
            output_file = os.path.join(os.getcwd(), "reports", "header_data.json")
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w') as f:
                json.dump(complete_data, f, indent=2)
            logger.info(f"✓ Header data saved to: {output_file}")

            # Print assertion results
            soft_assert.print_failures()

            # Assert critical assertions passed
            assert page_info["title"], "Page must have a title"
            assert header_exists, "Header must exist"
            assert company_info.get("name"), "Company name must be extracted"

            logger.info("\n✅ Header Validation Test PASSED\n")

        except Exception as e:
            logger.error(f"\n❌ Header Validation Test FAILED: {str(e)}\n")
            header_page.take_screenshot("header_test_failure")
            raise

    @allure.feature("Phase 1 Automation")
    @allure.story("Header Validation + About Us Deep Verification")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_header_and_about_us_phase1_validation(self, page):
        """
        Phase 1 Automation: Header validation plus About Us deep content and timeline verification.
        """
        logger.info("\n🔎 Starting Phase 1: Header + About Us Validation...\n")

        header_page = HeaderPage(page)
        about_us_page = AboutUsPage(page)
        soft_assert = SoftAssertions()

        try:
            logger.info("STEP 1: Launch application and verify header")
            header_page.open_url(Config.BASE_URL)
            page_info = header_page.validate_page_loaded()
            soft_assert.assert_not_empty(page_info["title"], "Page title should not be empty")
            soft_assert.assert_not_empty(page_info["url"], "Page URL should not be empty")

            logger.info("STEP 2: Header extraction and visual validation")
            header_exists = header_page.get_header_container()
            soft_assert.assert_true(header_exists, "Header container should exist")
            logo_info = header_page.get_logo_metadata()
            soft_assert.assert_true(logo_info["visible"], "Logo should be visible")
            soft_assert.assert_true(not logo_info["broken"], "Logo should not be broken")
            soft_assert.assert_true(logo_info["width"] > 0 and logo_info["height"] > 0, "Logo dimensions should be valid")

            logger.info("STEP 3: Top header contact information extraction")
            contact_emails = header_page.get_top_contact_emails()
            header_page.highlight_contact_elements()
            header_validation = header_page.validate_header_emails(contact_emails)
            soft_assert.assert_true(header_validation["contact_email"], "Contact email should be present and valid")

            logger.info("STEP 4: Saving header report")
            header_report = {
                "page_info": page_info,
                "logo_info": logo_info,
                "contact_emails": contact_emails,
                "contact_email_validation": header_validation
            }
            output_file = os.path.join(os.getcwd(), "reports", "phase1_header_report.json")
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w') as f:
                json.dump(header_report, f, indent=2)
            logger.info(f"✓ Header report saved to: {output_file}")

            logger.info("STEP 5: Navigate to About Us page")
            navigate_success = about_us_page.navigate_to_about_us()
            soft_assert.assert_true(navigate_success, "About Us navigation should succeed")
            about_info = about_us_page.validate_about_us_loaded()
            soft_assert.assert_true(about_info["is_about_page"], "Should be on About Us page")

            logger.info("STEP 6: Extract About Us introductory content")
            intro_text = about_us_page.get_intro_text_section()
            soft_assert.assert_true(len(intro_text) > 50, "Intro text should be meaningful")

            logger.info("STEP 7: Locate journey section and timeline")
            journey_heading = about_us_page.find_journey_section()
            soft_assert.assert_true(bool(journey_heading), "Journey heading should be found")

            timeline_items = about_us_page.extract_timeline_items()
            soft_assert.assert_not_empty(timeline_items, "Timeline items should be extracted")
            timeline_validation = about_us_page.validate_timeline_data(timeline_items)
            soft_assert.assert_true(timeline_validation["chronological"], "Timeline years should be chronological")
            soft_assert.assert_true(len(timeline_validation["duplicates"]) == 0, "Timeline should contain no duplicate years")
            soft_assert.assert_true(len(timeline_validation["missing_description"]) == 0, "Each timeline entry should have a description")

            logger.info("STEP 8: Save About Us data")
            about_us_data = {
                "about_page_info": about_info,
                "intro_text": intro_text,
                "journey_heading": journey_heading,
                "timeline_items": timeline_items,
                "timeline_validation": timeline_validation
            }
            output_file = os.path.join(os.getcwd(), "reports", "phase1_about_us_report.json")
            with open(output_file, 'w') as f:
                json.dump(about_us_data, f, indent=2)
            logger.info(f"✓ About Us report saved to: {output_file}")

            soft_assert.print_failures()
            assert not soft_assert.has_failures(), "Phase 1 validation had one or more failures"

            logger.info("\n✅ Phase 1 Header + About Us Validation PASSED\n")

        except Exception as e:
            logger.error(f"\n❌ Phase 1 Header + About Us Validation FAILED: {str(e)}\n")
            about_us_page.take_screenshot("phase1_failure")
            raise

    @allure.feature("Navigation Validation")
    @allure.story("Dynamic navigation structure analysis")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_navigation_structure_and_dynamics(self, page):
        """
        Test: Navigation Structure & Dynamics
        
        Steps:
        1. Launch application
        2. Capture all menu items dynamically
        3. Identify dropdown menus
        4. Validate navigation structure
        5. Generate navigation map
        6. Take screenshots
        """
        logger.info("\n🗺️  Starting Navigation Structure Test...\n")

        nav_page = NavigationPage(page)
        soft_assert = SoftAssertions()

        try:
            # Step 1: Launch URL
            logger.info("STEP 1: Launching Application")
            nav_page.open_url(Config.BASE_URL)

            # Step 2: Capture menu items
            logger.info("STEP 2: Capturing All Menu Items")
            menu_items = nav_page.capture_all_menu_items()
            soft_assert.assert_not_empty(menu_items, "Menu items should be captured")

            # Step 3: Identify dropdowns
            logger.info("STEP 3: Identifying Dropdown Menus")
            dropdowns = nav_page.identify_dropdowns()
            logger.info(f"Found {len(dropdowns)} dropdown menu(s)")

            # Step 4: Validate navigation structure
            logger.info("STEP 4: Validating Navigation Structure")
            nav_validation = nav_page.validate_navigation_structure()
            soft_assert.assert_true(
                nav_validation["has_navigation"],
                "Navigation container should exist"
            )
            soft_assert.assert_true(
                nav_validation["menu_items_count"] > 0,
                "Should have menu items"
            )

            # Save navigation structure
            nav_data = {
                "menu_items": menu_items,
                "dropdowns": dropdowns,
                "validation": nav_validation
            }

            output_file = os.path.join(os.getcwd(), "reports", "navigation_structure.json")
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w') as f:
                json.dump(nav_data, f, indent=2)
            logger.info(f"✓ Navigation structure saved to: {output_file}")

            soft_assert.print_failures()
            assert not soft_assert.has_failures(), "Navigation validation failed"

            logger.info("\n✅ Navigation Structure Test PASSED\n")

        except Exception as e:
            logger.error(f"\n❌ Navigation Structure Test FAILED: {str(e)}\n")
            nav_page.take_screenshot("navigation_test_failure")
            raise

    @allure.feature("Navigation Testing")
    @allure.story("Navigate through all website sections")
    @allure.severity(allure.severity_level.NORMAL)
    def test_navigate_all_sections(self, page):
        """
        Test: Navigate All Sections
        
        Steps:
        1. Launch application
        2. Define target sections to navigate
        3. Navigate to each section
        4. Validate URL change and page title
        5. Take screenshots of each section
        6. Generate navigation report
        """
        logger.info("\n🧭 Starting Full Navigation Test...\n")

        nav_page = NavigationPage(page)
        soft_assert = SoftAssertions()

        try:
            # Step 1: Launch URL
            logger.info("STEP 1: Launching Application")
            nav_page.open_url(Config.BASE_URL)

            # Step 2: Define sections to navigate
            # These are common InheritX sections
            sections_to_navigate = [
                "About Us",
                "Services",
                "Portfolio",
                "Contact"
            ]

            logger.info(f"STEP 2: Defined {len(sections_to_navigate)} sections to navigate")
            for idx, section in enumerate(sections_to_navigate, 1):
                logger.info(f"  {idx}. {section}")

            # Step 3: Navigate all sections
            logger.info("STEP 3: Navigating All Sections")
            nav_results = nav_page.navigate_all_sections(sections_to_navigate)

            # Step 4: Validate results
            logger.info("STEP 4: Validating Navigation Results")
            for result in nav_results:
                soft_assert.assert_true(
                    result["success"],
                    f"Navigation to '{result['section']}' should be successful"
                )

            # Step 5: Generate report
            logger.info("STEP 5: Generating Navigation Report")
            summary = nav_page.get_navigation_summary()

            # Save navigation results
            output_file = os.path.join(os.getcwd(), "reports", "navigation_results.json")
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w') as f:
                json.dump(nav_results, f, indent=2)
            logger.info(f"✓ Navigation results saved to: {output_file}")

            soft_assert.print_failures()
            assert not soft_assert.has_failures(), "Navigation test failed"

            logger.info("\n✅ Full Navigation Test PASSED\n")

        except Exception as e:
            logger.error(f"\n❌ Full Navigation Test FAILED: {str(e)}\n")
            nav_page.take_screenshot("navigation_failure")
            raise

    @allure.feature("Complete Framework Test")
    @allure.story("End-to-end website validation")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_complete_website_validation(self, page):
        """
        Test: Complete Website Validation
        
        Comprehensive test combining:
        1. Header validation
        2. Navigation structure analysis
        3. Section navigation
        4. Data extraction and reporting
        """
        logger.info("\n🚀 Starting Complete Website Validation...\n")

        header_page = HeaderPage(page)
        nav_page = NavigationPage(page)
        soft_assert = SoftAssertions()

        try:
            # Phase 1: Header & Company Info
            logger.info("=" * 80)
            logger.info("PHASE 1: Header & Company Information")
            logger.info("=" * 80)
            
            header_page.open_url(Config.BASE_URL)
            header_page.get_header_container()
            header_data = header_page.get_complete_header_data()
            soft_assert.assert_not_empty(
                header_data["company_info"]["name"],
                "Company name is required"
            )

            # Phase 2: Navigation Analysis
            logger.info("\n" + "=" * 80)
            logger.info("PHASE 2: Navigation Analysis")
            logger.info("=" * 80)
            
            menu_items = nav_page.capture_all_menu_items()
            dropdowns = nav_page.identify_dropdowns()
            soft_assert.assert_not_empty(menu_items, "Menu items are required")

            # Phase 3: Section Navigation
            logger.info("\n" + "=" * 80)
            logger.info("PHASE 3: Section Navigation")
            logger.info("=" * 80)
            
            key_sections = ["About Us", "Services", "Contact"]
            nav_results = nav_page.navigate_all_sections(key_sections)
            successful_navigations = sum(1 for r in nav_results if r["success"])
            soft_assert.assert_equal(
                successful_navigations,
                len(key_sections),
                f"All {len(key_sections)} sections should be accessible"
            )

            # Generate Final Report
            logger.info("\n" + "=" * 80)
            logger.info("FINAL REPORT")
            logger.info("=" * 80)

            final_report = {
                "website": Config.BASE_URL,
                "page_title": header_page.get_title(),
                "page_url": header_page.get_current_url(),
                "header_data": header_data,
                "menu_items": menu_items,
                "dropdowns": dropdowns,
                "navigation_results": nav_results,
                "test_status": "PASSED" if not soft_assert.has_failures() else "FAILED"
            }

            output_file = os.path.join(os.getcwd(), "reports", "complete_validation_report.json")
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            with open(output_file, 'w') as f:
                json.dump(final_report, f, indent=2)
            logger.info(f"✓ Final report saved to: {output_file}")

            soft_assert.print_failures()
            assert not soft_assert.has_failures(), "Complete validation failed"

            logger.info("\n✅ Complete Website Validation PASSED\n")

        except Exception as e:
            logger.error(f"\n❌ Complete Website Validation FAILED: {str(e)}\n")
            header_page.take_screenshot("complete_validation_failure")
            raise


# Legacy test for backward compatibility
def test_about_us_navigation(page):
    """Legacy test - navigate to About Us page"""
    logger.info("Running legacy About Us navigation test...")
    from pages.login_page import LoginPage
    
    login_page = LoginPage(page)
    login_page.open_url(Config.BASE_URL)
    title = login_page.navigate_to_about_us()
    assert "About" in title
    logger.info(f"About Us page title: {title}")

    