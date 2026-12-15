import json
import urllib.request
from bs4 import BeautifulSoup

SCHOLAR_ID = "a2bLW40AAAAJ&hl"  # Replace with your 12-character ID from ?user=XXXXXXXXXXXX


def main():
    if not SCHOLAR_ID or SCHOLAR_ID == "YOUR_SCHOLAR_ID":
        raise ValueError("Set SCHOLAR_ID in update_scholar.py to your Google Scholar user ID.")

    url = f"https://scholar.google.com/citations?user={SCHOLAR_ID}&hl=en&cstart=0&pagesize=100"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        },
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8")

    soup = BeautifulSoup(html, "html.parser")
    pubs = []

    for row in soup.select("tr.gsc_a_tr"):
        title_el = row.select_one("a.gsc_a_at")
        meta_els = row.select("div.gs_gray")
        year_el = row.select_one("td.gsc_a_y span.gsc_a_h")
        cite_el = row.select_one("td.gsc_a_c a.gsc_a_ac")

        if not title_el:
            continue

        href = title_el.get("href", "")
        full_url = f"https://scholar.google.com{href}" if href.startswith("/") else href
        citations_text = cite_el.get_text(strip=True) if cite_el else ""

        pubs.append({
            "title": title_el.get_text(strip=True),
            "authors": meta_els[0].get_text(strip=True) if len(meta_els) > 0 else "",
            "venue": meta_els[1].get_text(strip=True) if len(meta_els) > 1 else "",
            "year": year_el.get_text(strip=True) if year_el else "",
            "citations": int(citations_text) if citations_text.isdigit() else 0,
            "url": full_url,
        })

    if not pubs:
        raise RuntimeError(
            "No publications parsed — verify SCHOLAR_ID or check if Google Scholar returned a CAPTCHA."
        )

    with open("publications.json", "w", encoding="utf-8") as f:
        json.dump(pubs, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(pubs)} publications strictly from Google Scholar profile {SCHOLAR_ID}")


if __name__ == "__main__":
    main()