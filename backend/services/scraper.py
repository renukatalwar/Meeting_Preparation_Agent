import requests
from bs4 import BeautifulSoup


def scrape(url):

    try:

        html = requests.get(
            url,
            timeout=4,
            headers={
                "User-Agent":"Mozilla/5.0"
            }
        )

        soup = BeautifulSoup(
            html.text,
            "html.parser"
        )

        return soup.get_text(" ", strip=True)[:5000]

    except:

        return ""