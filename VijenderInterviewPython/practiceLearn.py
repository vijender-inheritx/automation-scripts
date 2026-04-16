from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        slow_mo=1000,
        args=[
            "--disable-notifications",
            "--start-maximized"
        ]
    )

    # BLOCK ADS + CREATE CONTEXT
    context = browser.new_context()
    context.route("**/*", lambda route: route.abort()
        if any(x in route.request.url for x in ["googleads", "doubleclick", "googlesyndication"])
        else route.continue_()
    )

    page = context.new_page()
    page.goto("https://demo.automationtesting.in/Register.html")
    print(page.url)
    page.wait_for_timeout(3000)

    # REMOVE ANY REMAINING IFRAMES
    page.evaluate("document.querySelectorAll('iframe').forEach(el => el.remove())")
    page.wait_for_timeout(1000)

    # HELPER: Highlight element with RED border
    def highlight(locator):
        locator.evaluate("el => el.style.border = '3px solid red'")
        page.wait_for_timeout(500)

    # FIRST NAME
    fname = page.locator("//input[@placeholder='First Name']")
    highlight(fname)
    fname.fill("Vijender")
    page.wait_for_timeout(1000)

    # LAST NAME
    lname = page.locator("//input[@placeholder='Last Name']")
    highlight(lname)
    lname.fill("Singh")
    page.wait_for_timeout(1000)

    # ADDRESS
    address = page.locator("//textarea[@ng-model='Adress']")
    highlight(address)
    address.fill("The Sun Villa Society Bell Canal Road, Vadodara Gujarat 390012")
    page.wait_for_timeout(1000)

    # EMAIL
    email = page.locator("//input[@type='email']")
    highlight(email)
    email.fill("vijender@gmail.com")
    page.wait_for_timeout(1000)

    # PHONE
    phone = page.locator("//input[@type='tel']")
    highlight(phone)
    phone.fill("9876543210")
    page.wait_for_timeout(1000)

    # GENDER
    gender = page.locator("//input[@value='Male']")
    highlight(gender)
    gender.check()
    page.wait_for_timeout(1000)

    # HOBBY CHECKBOX
    hobby = page.locator("//input[@id='checkbox1']")
    highlight(hobby)
    hobby.check()
    page.wait_for_timeout(1000)

    # LANGUAGE - open dropdown then select French
    language_box = page.locator("//div[@id='msdd']")
    highlight(language_box)
    language_box.click()
    page.wait_for_timeout(1000)

    mylist = page.locator("//li[@class='ng-scope']")
    for i in range(mylist.count()):
        text = mylist.nth(i).inner_text()
        print("Language option:", text)
        if "FRENCH" in text.upper():
            mylist.nth(i).click()
            print("Selected Language: French")
            page.locator("//div[@class='row ']").click()
            break
    page.wait_for_timeout(1000)

    # SKILLS DROPDOWN
    skill_dropdown = page.locator("//select[@id='Skills']")
    highlight(skill_dropdown)
    myskilllist = page.locator("//select[@id='Skills']/option")
    for j in range(myskilllist.count()):
        text2 = myskilllist.nth(j).inner_text()
        print("Skill option:", text2)
        if "UI" in text2.upper():
            skill_dropdown.select_option(index=j)
            print("Selected Skill:", text2)
            break
    page.wait_for_timeout(1000)

    # COUNTRY DROPDOWN
    country_box = page.locator("//span[@class='select2-selection select2-selection--single']")
    highlight(country_box)
    country_box.click()
    page.wait_for_timeout(2000)

    mycountrylist = page.locator("//li[contains(@class,'select2-results__option')]")
    for k in range(mycountrylist.count()):
        text3 = mycountrylist.nth(k).inner_text()
        print("Country option:", text3)
        if "INDIA" in text3.upper():
            mycountrylist.nth(k).click()
            print("Selected Country: India")
            break
    page.wait_for_timeout(1000)

    # YEAR DROPDOWN
    year_dropdown = page.locator("//select[@id='yearbox']")
    highlight(year_dropdown)
    year_dropdown.select_option(value="2001")
    print("Selected Year: 2001")
    page.wait_for_timeout(1000)

    # MONTH DROPDOWN
    month_dropdown = page.locator("//select[@ng-model='monthbox']")
    highlight(month_dropdown)
    month_dropdown.select_option(label="January")
    print("Selected Month: January")
    page.wait_for_timeout(1000)

    # DAY DROPDOWN
    day_dropdown = page.locator("//select[@id='daybox']")
    highlight(day_dropdown)
    day_dropdown.select_option(index=13)
    print("Selected Day: 13")
    page.wait_for_timeout(3000)

    #page.scroll_into_view_if_needed()
    print("it is scrolled")
    page.evaluate("window.scrollTo(0,document.body.scrollHeight)")
#password
    password = page.locator("//input[@id='firstpassword']")
    highlight(password)
    password.fill("Vijender@123")
    page.wait_for_timeout(1000)
#reenter password
    repassword = page.locator("//input[@id='secondpassword']")
    highlight(repassword)
    repassword.fill("Vijender@123")
    page.wait_for_timeout(1000)
#submit 
    submit_btn = page.locator("//button[@id='submitbtn']")
    highlight(submit_btn)
    submit_btn.click()
    input("Press Enter to close...")
