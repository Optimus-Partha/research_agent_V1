import requests
import urllib3
from lxml import html, etree
from lxml_html_clean import Cleaner
import trafilatura


def extract_text_from_html(url: str) -> str:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    cleaner = Cleaner(
        scripts=True,      # Removes <script>
        javascript=True,   # Removes onclick attributes
        comments=True,     # Removes <!-- comments -->
        style=True,        # Removes <style>
        links=True,        # Removes <link>
        page_structure=False  # Keeps <body> tags etc (optional)
    )
    response = requests.get(url, verify=False)
    html_content = response.content
    tree = html.fromstring(html_content)
    cleaned_html = cleaner.clean_html(tree)
    return cleaned_html.text_content().strip()


def extract_text_with_trafilatura(url: str) -> str:
    results = []
    downloaded = trafilatura.fetch_url(url)
    if downloaded:
        clean_text = trafilatura.extract(downloaded,
                                         include_links=False,
                                         include_formatting=True,
                                         include_comments=False)
        results.append({
            "url": url,
            "content": clean_text})
    return results


if __name__ == "__main__":
    url = "https://www.oilpriceapi.com/live/wti-crude-oil-price"
    text = extract_text_from_html(url)
    print(text)
    print('\n\n\n\n\n\n\n\n\n\n\n\n\n')
    text = extract_text_with_trafilatura(url)
    print(text)
