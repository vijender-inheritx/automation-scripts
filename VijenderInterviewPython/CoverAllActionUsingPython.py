from playwright.sync_api import sync_playwright

MyDropdownText = "Group 2, option 1"
MyDropdownText2 = "Mr."

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False, slow_mo=1000)
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    page.goto("https://demoqa.com/select-menu")

    # ---------------- FIRST DROPDOWN ----------------
    page.locator("#react-select-2-input").click()

    elements = page.locator("//div[contains(@class,'-option')]")
    count = elements.count()

    if count > 0:
        print("Options found in dropdown")

    for i in range(count):
        text = elements.nth(i).inner_text()
        print(text)

        if text.strip() == MyDropdownText:
            elements.nth(i).click()
            print("Selected option:", MyDropdownText)
            break

    # ---------------- SECOND DROPDOWN ----------------
    page.locator("#react-select-3-input").click()

    dropdown2 = page.locator("//div[contains(@class,'-option')]")
    count2 = dropdown2.count()

    for i in range(count2):
        text2 = dropdown2.nth(i).inner_text()
        print(text2)

        if text2.strip() == MyDropdownText2:
            dropdown2.nth(i).click()
            print("Selected option:", MyDropdownText2)
            break

    input("Press Enter to close...")