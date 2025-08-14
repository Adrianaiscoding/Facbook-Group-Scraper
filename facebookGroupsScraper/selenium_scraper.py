from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import time
import pandas as pd
from config import FB_EMAIL, FB_PASSWORD, SCROLL_PAUSE_TIME

class FacebookSeleniumScraper:
    def __init__(self):
        options = webdriver.ChromeOptions()
        options.add_argument('--disable-notifications')
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
    def login(self):
        self.driver.get('https://www.facebook.com')
        
        # Handle login
        email_field = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "email"))
        )
        password_field = self.driver.find_element(By.ID, "pass")
        
        email_field.send_keys(FB_EMAIL)
        password_field.send_keys(FB_PASSWORD)
        password_field.submit()
        
        # Wait for login to complete
        time.sleep(5)
    
    def scrape_group_members(self, group_url):
        self.driver.get(f"{group_url}/members")
        members_data = []
        
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        while True:
            # Scroll to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(SCROLL_PAUSE_TIME)
            
            # Get member elements
            member_elements = self.driver.find_elements(
                By.CSS_SELECTOR, 
                '[class*="x1y1aw1k xn6708d"] a'
            )
            
            for element in member_elements:
                try:
                    name = element.text
                    profile_url = element.get_attribute('href')
                    if name and profile_url and not any(d['profile_url'] == profile_url for d in members_data):
                        members_data.append({
                            'name': name,
                            'profile_url': profile_url
                        })
                except:
                    continue
            
            # Calculate new scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            # Break if no more content or reached target number
            if new_height == last_height or len(members_data) >= 150000:
                break
                
            last_height = new_height
            
        return members_data
    
    def save_to_csv(self, data, filename):
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
    def close(self):
        self.driver.quit() 