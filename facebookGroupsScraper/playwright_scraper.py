from playwright.sync_api import sync_playwright
import time
import pandas as pd
from config import FB_EMAIL, FB_PASSWORD, SCROLL_PAUSE_TIME

class FacebookPlaywrightScraper:
    def __init__(self):
        playwright = sync_playwright().start()
        self.browser = playwright.chromium.launch(headless=False)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        
    def login(self):
        self.page.goto('https://www.facebook.com')
        
        # Handle cookies popup - wait for and click "Accept All" button
        try:
            # Wait for the cookies dialog to appear (max 50 seconds)
            accept_button = self.page.wait_for_selector('[data-testid="cookie-policy-manage-dialog-accept-button"]', timeout=5000)
            if accept_button:
                accept_button.click()
                # Wait a bit after clicking accept
                time.sleep(1)
        except Exception as e:
            print("No cookies popup found or already accepted")
        
        # Handle login
        self.page.fill('#email', FB_EMAIL)
        self.page.fill('#pass', FB_PASSWORD)
        self.page.press('#pass', 'Enter')
        
        # Wait for login to complete
        self.page.wait_for_load_state('networkidle')
    
    def scrape_group_members(self, group_url):
        self.page.goto(f"{group_url}/members")
        members_data = []
        
        while True:
            # Wait for member elements to be visible
            self.page.wait_for_selector('[class*="x1y1aw1k xn6708d"] a')
            
            # Get member elements
            member_elements = self.page.query_selector_all('[class*="x1y1aw1k xn6708d"] a')
            
            for element in member_elements:
                try:
                    name = element.text_content()
                    profile_url = element.get_attribute('href')
                    if name and profile_url and not any(d['profile_url'] == profile_url for d in members_data):
                        members_data.append({
                            'name': name,
                            'profile_url': profile_url
                        })
                except Exception as e:
                    continue
            
            # Get current and new heights for scroll detection
            last_height = self.page.evaluate('document.documentElement.scrollHeight')
            
            # Scroll to bottom
            self.page.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
            time.sleep(SCROLL_PAUSE_TIME)
            
            # Get new height
            new_height = self.page.evaluate('document.documentElement.scrollHeight')
            
            # Break if no more content or reached target number
            if new_height == last_height or len(members_data) >= 150000:
                break
                
        return members_data
    
    def save_to_csv(self, data, filename):
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
    def close(self):
        self.context.close()
        self.browser.close() 