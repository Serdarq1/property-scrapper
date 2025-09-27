import time
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

ZILLOW_URL = "https://www.emlakjet.com/kiralik-konut/izmir-karsiyaka?oda_sayisi[]=3&oda_sayisi[]=5&oda_sayisi[]=7&siralama=3&semt[]=bostanli-10002372&semt[]=nergiz-10002158&mahalle[]=izmir-karsiyaka-fikri-altay-mahallesi-34927&mahalle[]=izmir-karsiyaka-mavisehir-mahallesi-34931&mahalle[]=izmir-karsiyaka-bostanli-mahallesi-34922&mahalle[]=izmir-karsiyaka-dedebasi-mahallesi-34924&mahalle[]=izmir-karsiyaka-yali-mahallesi-34937&mahalle[]=izmir-karsiyaka-atakent-mahallesi-34918&mahalle[]=izmir-karsiyaka-nergiz-mahallesi-34932&mahalle[]=izmir-karsiyaka-semikler-mahallesi-34934&mahalle[]=izmir-karsiyaka-demirkopru-mahallesi-34925&mahalle[]=izmir-karsiyaka-goncalar-mahallesi-34928"
FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSeFvdnQHXi53rXKXl9Cgb6JVE5zmJqdMBrcmUrbRTP6lx30kg/viewform?usp=header"
SPREADSHEET_URL = "https://docs.google.com/spreadsheets/d/1KW9YZDxf-GBhdxNwqOTylHqmCUEVcxcK0CZlxMfr7OM/edit?resourcekey=&gid=278771671#gid=278771671"

chrome_opts = Options()
chrome_opts.add_argument("--window-size=1200,900")
chrome_opts.add_argument("--lang=tr-TR")
chrome_opts.add_argument("--disable-blink-features=AutomationControlled")
chrome_opts.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(options=chrome_opts)
wait = WebDriverWait(driver, 15)

driver.get(ZILLOW_URL)
try:
    btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button#onetrust-accept-btn-handler, button[title*='Kabul']")))
    btn.click()
    time.sleep(0.5)
except Exception:
    pass

wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.styles_wrapper__587DT")))
soup = BeautifulSoup(driver.page_source, "html.parser")

base = "https://www.emlakjet.com"

property_links = []
for a in soup.find_all("a", {"class": "styles_wrapper__587DT"}):
    href = a.get("href") or ""
    property_links.append(urljoin(base, href))

titles = []
for h in soup.find_all("h3", {"class": "styles_title__aKEGQ"}):
    titles.append(h.get_text(strip=True))

rent_prices = []
for s in soup.find_all("span", {"class": "styles_price__F3pMQ"}):
    rent_prices.append(s.get_text(strip=True))

property_addresses = []
for s in soup.find_all("span", {"class": "styles_location__OwJiQ"}):
    property_addresses.append(s.get_text(strip=True))

rooms, sizes_m2 = [], []
for div in soup.select("div.styles_quickinfoWrapper__Vsnk5"):
    parts = [p.strip() for p in div.get_text(separator="|", strip=True).split("|")]
    room = next((p for p in parts if "+" in p), "")
    size_full = next((p for p in parts if "m²" in p or "m2" in p), "")
    size_num = size_full.split()[0] if size_full else ""
    rooms.append(room)
    sizes_m2.append(size_num)

n = min(len(property_links), len(titles), len(rent_prices), len(property_addresses))
property_links = property_links[:n]
titles = titles[:n]
rent_prices = rent_prices[:n]
property_addresses = property_addresses[:n]
rooms = rooms[:n]
sizes_m2 = sizes_m2[:n]

driver.get(FORM_URL)

for i in range(n):
    wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="mG61Hd"]')))
    # Title
    title_input = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[2]/div[1]//input')))
    title_input.clear()
    title_input.send_keys(titles[i])

    # Price
    price = driver.find_element(By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[2]/div[3]//input')
    price.clear()
    price.send_keys(rent_prices[i])

    # Address
    address = driver.find_element(By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[2]/div[4]//input')
    address.clear()
    address.send_keys(property_addresses[i])

    # Link
    links = driver.find_element(By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[2]/div[5]//input')
    links.clear()
    links.send_keys(property_links[i])

    # Submit
    submit_btn = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[3]//span')))
    submit_btn.click()
    time.sleep(1.0)

    # Submit another response
    try:
        return_link = wait.until(EC.element_to_be_clickable((By.XPATH, '//a[contains(@href,"viewform")]')))
        return_link.click()
    except Exception:
        driver.get(FORM_URL)


driver.get(SPREADSHEET_URL)
time.sleep(3)
driver.quit()
