import json
from scholarly import scholarly

SCHOLAR_ID = "YOUR_SCHOLAR_ID"  # e.g., "AbCdEf123456"

def main():
    author = scholarly.search_author_id(SCHOLAR_ID)
    author = scholarly.fill(author, sections=["publications"])

    pubs = []
    for pub in author.get("publications", []):
        filled = scholarly.fill(pub)
        bib = filled.get("bib", {})
        pubs.append({
            "title": bib.get("title", "Untitled"),
            "authors": bib.get("author", ""),
            "venue": bib.get("journal") or bib.get("conference") or bib.get("publisher") or "",
            "year": str(bib.get("pub_year", "")),
            "citations": filled.get("num_citations", 0),
            "url": filled.get("pub_url") or f"https://scholar.google.com/citations?view_op=view_citation&user={SCHOLAR_ID}&citation_for_view={filled.get('author_pub_id', '')}"
        })

    # Sort newest first
    pubs.sort(key=lambda x: x["year"], reverse=True)

    with open("publications.json", "w", encoding="utf-8") as f:
        json.dump(pubs, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(pubs)} publications to publications.json")

if __name__ == "__main__":
    main()