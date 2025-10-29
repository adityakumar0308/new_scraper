from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from curl_cffi import requests as cureq
import time
import json

# --- Selenium Part to get Cookies ---
options = webdriver.ChromeOptions()
options.add_argument('--headless') # Run without opening a visible browser window
options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36') # Set user agent
# Add other options as needed (e.g., disable images)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

print("Navigating with Selenium...")
driver.get("https://xueqiu.com/S/00853") # Go to the page that sets cookies
time.sleep(5) # Wait for page and potential JS to load/set cookies (adjust as needed)

# --- Add login steps here if needed ---
# driver.find_element(...).send_keys(...)
# driver.find_element(...).click()
# time.sleep(5) # Wait after login

print("Extracting cookies from Selenium...")
selenium_cookies = driver.get_cookies()
driver.quit()

# Format cookies for requests/curl_cffi
cookie_string = "; ".join([f"{cookie['name']}={cookie['value']}" for cookie in selenium_cookies])
print("Extracted Cookie String:", cookie_string)

# --- curl_cffi Part using Extracted Cookies ---
api_url = "https://xueqiu.com/query/v1/symbol/search/status.json?count=10&comment=0&symbol=00853&hl=0&source=all&sort=time&page=1&q=&type=30" # Again, md5 param might be needed or not

headers = {
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9',
    'cookie': cookie_string, # Use the cookie string extracted from Selenium
    'referer': 'https://xueqiu.com/S/00853',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
    'x-requested-with': 'XMLHttpRequest',
     # Keep other necessary headers
    'priority': 'u=1, i',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
}

try:
    print("\nFetching API data with extracted cookies...")
    resp = cureq.get(api_url, headers=headers, impersonate="chrome")
    print(f"API Status Code: {resp.status_code}")
    json_data = resp.json()
    print("API JSON Response:")
    print(json.dumps(json_data, indent=4, ensure_ascii=False))

except Exception as e:
    print(f"An error occurred during API call: {e}")
    print("Response text:", resp.text)