import requests
from bs4 import BeautifulSoup
import json
import os

BASE_URL = "https://www.gov.ie/en/department-of-agriculture-food-and-the-marine/services/agri-climate-rural-environment-scheme-acres/"

session = requests.Session()

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
    "Referer": "https://www.gov.ie/",
}

def warmup():
    # IMPORTANT: establish persistent cookies
    session.get("https://www.gov.ie/", headers=HEADERS, timeout=20)
    session.get("https://www.gov.ie/en/", headers=HEADERS, timeout=20)

def fetch(url):
    r = session.get(url, headers=HEADERS, timeout=20)

    if r.status_code != 200:
        print("FAILED:", r.status_code)
        print(r.text[:200])
        return None

    return r.text

def parse(html):
    soup = BeautifulSoup(html, "lxml")
    main = soup.find("main")

    for tag in main(["script", "style", "nav", "footer"]):
        tag.decompose()

    sections = []
    current = None

    for el in main.find_all(["h2", "h3", "p", "li"]):
        text = el.get_text(strip=True)

        if not text:
            continue

        if el.name in ["h2", "h3"]:
            current = {"heading": text, "content": []}
            sections.append(current)
        else:
            if current:
                current["content"].append(text)

    return {
        "url": BASE_URL,
        "title": soup.title.get_text(strip=True),
        "sections": sections
    }

def main_run():
    warmup()

    html = fetch(BASE_URL)

    if not html:
        print("Blocked or failed fetch")
        return

    doc = parse(html)

    os.makedirs("data/json", exist_ok=True)

    with open("data/json/acres.json", "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)

    print("Saved OK → data/json/acres.json")

if __name__ == "__main__":
    main_run()