from playwright_scraper import FacebookPlaywrightScraper

def main():
    scraper = FacebookPlaywrightScraper()
    try:
        scraper.login()
        members = scraper.scrape_group_members('https://www.facebook.com/groups/realestategrouponline')
        scraper.save_to_csv(members, 'members.csv')
    finally:
        scraper.close()

if __name__ == "__main__":
    main() 