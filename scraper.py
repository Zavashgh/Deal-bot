import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


def scrape_listings(url):
    all_listings = []

    options = Options()
    options.add_argument('--disable-blink-features=AutomationControlled')
    # options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(url)
        time.sleep(5)

        items = driver.find_elements(By.CSS_SELECTOR, '[data-testid="rich-card"]')

        if not items:
            driver.quit()
            return []

        discovered_items = []
        for item in items:
            try:
                title = item.find_element(By.CSS_SELECTOR, '[data-testid="listing-title"]').text
                price = item.find_element(By.CSS_SELECTOR, '[data-testid="listing-price"]').text
                timeposted = item.find_element(By.CSS_SELECTOR, '[data-testid="listing-date"]').text
                link = item.find_element(By.TAG_NAME, 'a').get_attribute('href')

                if 'min' in timeposted or 'minute' in timeposted:
                    discovered_items.append({
                        'Title': title,
                        'Price': price,
                        'Time Posted': timeposted,
                        'Link': link
                    })
            except Exception:
                continue 

        if not discovered_items:
            driver.quit()
            return []

        for entry in discovered_items:
            try:
                driver.get(entry['Link'])
                time.sleep(2)
                desc = driver.find_element(By.CSS_SELECTOR, '[data-testid="vip-description-wrapper"]').text
                
                all_listings.append({
                    'Title': entry['Title'],
                    'Price': entry['Price'],
                    'Description': desc,
                    'Link': entry['Link'],
                    'Time Posted': entry['Time Posted']
                })
            except Exception as e:
                print(f"Failed to get details for {entry['Title']}: {e}")
                continue

    except Exception as e:
        print(f'Scraping failed or element missing: {e}')
        driver.quit()
        return []

    driver.quit()
    return all_listings