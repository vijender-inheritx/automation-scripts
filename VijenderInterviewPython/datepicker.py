from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, args=["--start-fullscreen"])    
    page=browser.new_page()
    page.goto("https://www.globalsqa.com/demo-site/datepicker/")
    page.wait_for_timeout(6000)
    page.reload()
    frame1 = page.frame_locator("(//iframe[@class='demo-frame'])[1]")
    frame1.locator("//input[@id='datepicker']").click()
    frame2 = page.frame_locator("(//iframe[@class='demo-frame'])[2]")
    frame2.locator("//input[@id='datepicker']").click()

# iframe 3 - third one
frame3 = page.frame_locator("(//iframe[@class='demo-frame'])[3]")
frame3.locator("//input[@id='datepicker']").click()
page.wait_for_selector("")
month="march"
year="2027"
day="16"

while True:
        current_month= page.locator("").inner_text()
        current_year= page.locator("").inner_text()
        print(current_month,current_year)
        if current_month.strip()==month and current_year.strip()==year:
            break
        else:
            page.locator("").click()
            page.wait_for_timeout(500)

    