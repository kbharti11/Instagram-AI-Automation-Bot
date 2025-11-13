from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import time
import os
from dotenv import load_dotenv

# ==== Load Environment Variables ====
load_dotenv()
INSTAGRAM_URL = os.getenv("INSTAGRAM_URL", "https://www.instagram.com/explore/tags/trendingaudio/")
SCROLL_TIMES = int(os.getenv("SCROLL_TIMES", 5))
HEADLESS = os.getenv("HEADLESS", "False").lower() == "true"
FETCH_INTERVAL = int(os.getenv("FETCH_INTERVAL", 600))  # in seconds

# ==== WebDriver Setup ====
options = Options()
options.headless = HEADLESS

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)

driver.get(INSTAGRAM_URL)
time.sleep(5)  # Wait for page to load

# ==== Functions ====
def get_trending_hashtags():
    for _ in range(SCROLL_TIMES):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)

    hashtags = driver.find_elements(By.XPATH, '//a[contains(@href, "/explore/tags/")]')
    trending_hashtags = [h.text for h in hashtags if h.text.startswith('#')]
    return trending_hashtags

# ==== Main Loop ====
while True:
    print("Fetching trending hashtags...")
    trending_hashtags = get_trending_hashtags()
    print("Trending Hashtags on Instagram:")
    for idx, hashtag in enumerate(trending_hashtags[:20], 1):
        print(f"{idx}. {hashtag}")

    print(f"\nWaiting for next fetch ({FETCH_INTERVAL} seconds)...")
    time.sleep(FETCH_INTERVAL)

driver.quit()
