from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, args=["--start-fullscreen"])
    page = browser.new_page()

    # STEP 1: OPEN URL
    page.goto("https://www.irctc.co.in/nget/train-search")
    page.wait_for_timeout(3000)

    # STEP 2: FROM STATION
    page.locator("(//input[@role='searchbox'])[1]").fill("AJMER")
    page.keyboard.press("Enter")
    page.wait_for_timeout(2000)

    elements = page.locator("//li[contains(@class,'ui-autocomplete-list-item')]")

    for i in range(elements.count()):
        text = elements.nth(i).inner_text()
        print("from option:", text)

        if "AJMER" in text.upper():
            elements.nth(i).click()
            print("Selected FROM:", text)
            break 

    # STEP 3: TO STATION
    page.locator("(//input[@role='searchbox'])[2]").fill("Jaipur")
    page.keyboard.press("Enter")
    page.wait_for_timeout(2000)

    elements2 = page.locator("//li[contains(@class,'ui-autocomplete-list-item')]")
    for i in range(elements2.count()):
        text2 = elements2.nth(i).inner_text()
        print("TO option:", text2)

        if "JAIPUR" in text2.upper():
            elements2.nth(i).click()
            print("Selected TO:", text2)
            page.wait_for_timeout(2000)
            break

    # STEP 4: DATE PICKER (ONLY THIS PART FIXED)
    print("Opening calendar...")
    page.locator("//input[@class='ng-tns-c69-9 ui-inputtext ui-widget ui-state-default ui-corner-all ng-star-inserted']").click()

    page.wait_for_selector("//span[contains(@class,'ui-datepicker-month')]")

    month = "May"
    year = "2026"
    day = "15"

    while True:
        # dynamic month/year (fixed)
        current_month = page.locator("(//span[contains(@class,'ui-datepicker-month')])[1]").inner_text()
        current_year = page.locator("(//span[contains(@class,'ui-datepicker-year')])[1]").inner_text()
 
        print(current_month, current_year)

        if current_month.strip() == month and current_year.strip() == year:
            break
        else:
            # same next button locator (your style preserved)
            page.locator("//span[contains(@class,'ui-datepicker-next-icon')]").click()
            page.wait_for_timeout(500)

    # dynamic day selection (fixed)
    page.locator(f"//a[text()='{day}' and not(contains(@class,'ui-state-disabled'))]").click()

    print(f"Selected Date: {day} {month} {year}")
    page.wait_for_timeout(2000)

    # STEP 5: CLASS DROPDOWN
    page.locator("(//div[contains(@class,'ui-dropdown-trigger')])[1]").click()
    page.wait_for_timeout(2000)

    ele4 = page.locator("//span[@class='ng-star-inserted']")
    for i in range(ele4.count()):
        text4 = ele4.nth(i).inner_text()
        print(text4)

        if text4.strip() == "AC First Class (1A)":
            ele4.nth(i).click()
            print("Selected Class:", text4)
            page.wait_for_timeout(2000)
            break

    # STEP 6: QUOTA DROPDOWN
    page.locator("(//div[@role='button'])[2]").click()
    page.wait_for_timeout(2000)

    all_options = page.locator("//p-dropdownitem")
    for i in range(all_options.count()):
        text3 = all_options.nth(i).inner_text()
        print("Quota option:", text3)

        if text3.strip() == "TATKAL":
            all_options.nth(i).click()
            print("Selected Quota:", text3)
            page.wait_for_timeout(2000)
            break

    # STEP 7: SEARCH BUTTON
    page.wait_for_timeout(2000)
    page.locator("//label[text()='Flexible With Date']").click()
    page.wait_for_timeout(2000)
    page.locator("//button[@class='search_btn train_Search']").click()

    # STEP 8: SCROLL AND PRINT ALL TRAINS
    page.wait_for_timeout(3000)

    for _ in range(10):
        page.keyboard.press("End")
        page.wait_for_timeout(1000)

    page.wait_for_timeout(2000)

    trains = page.locator("//div[@class='dull-back no-pad col-xs-12']")
    count = trains.count()

    print(f"\nTotal Trains Found: {count}")
    print("=" * 50)

    for i in range(count):
        try:
            train = trains.nth(i)
            train.scroll_into_view_if_needed()
            page.wait_for_timeout(500)
            text = train.inner_text()

            print(f"Train {i+1}:")
            print(text)
            print("=" * 50)
        except:
            print(f"Train {i+1}: Could not read")
            continue

    input("Press Enter to close...")
    browser.close()