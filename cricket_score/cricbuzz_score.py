from playwright.sync_api import sync_playwright
from datetime import datetime

## Git Push Test
## Function to fetch live cricket scores from Cricbuzz
##def fetch_live_cricket_scores():
##  open the browser - go to cricbuzz -- click on Live Scores -- take the screenshot

with sync_playwright() as p:
        print('Launch the browser in non-headless mode')
        browser = p.chromium.launch(headless=False)  

        print('Open a new page and navigate to Cricbuzz')
        page = browser.new_page()  # Create a new page
        page.goto("https://www.cricbuzz.com/")  # Navigate to Cricbuzz website


        print('Click on the "Live Scores" link')   
        page.click("text=Live Scores")

        #add a wait to ensure the live scores section is loaded
        print('Waiting for the live scores section to load...')

        print('Wait for the live scores section to load')
        page.wait_for_selector('span.font-medium.wb\\:font-semibold.text-cbTxtSec')
        score = page.inner_text('span.font-medium.wb\\:font-semibold.text-cbTxtSec')
        print(f"Live Score: {score}")

        # Take a screenshot of the live scores section
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_filename = f"live_scores_{timestamp}.png"
        page.screenshot(path=screenshot_filename)
        print(f"Screenshot saved as '{screenshot_filename}'")

        browser.close()  # Close the browser
