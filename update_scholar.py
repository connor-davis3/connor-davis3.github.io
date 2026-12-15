import json
import urllib.request

AUTHOR_NAME = "Connor Davis"
INSTITUTION_FILTER = "Ohio State"  # Helps disambiguate common names

def main():
    query = urllib.parse.quote(AUTHOR_NAME)
    url = f"https://api.openalex.org/authors?search={query}"
    req = urllib.request.Request(url, headers={"User-Agent": "mailto:connor@example.com"})
    with urllib.request.urlopen(req) as resp:
        authors = json.loads(resp.read().decode()).get("results", [])

    author_id = None
    for a in authors:
        affils = " ".join(inst.get("display_name", "") for inst in a.get("affiliations", []))
        if INSTITUTION_FILTER.lower() in affils.lower():
            author_id = a["id"].split("/")[-1]
            break
    if not author_id and authors:
        author_id = authors[0]["id"].split("/")[-1]

    works_url = f"https://api.openalex.org/works?filter=author.id:{author_id}&sort=publication_year:desc&per-page=50"
    req = urllib.request.Request(works_url, headers={"User-Agent": "mailto:connor@example.com"})
    with urllib.request.urlopen(req) as resp:
        works = json.loads(resp.read().decode()).get("results", [])

    pubs = []
    for w in works:
        authors_list = [a["author"]["display_name"] for a in w.get("authorships", [])]
        venue = (w.get("primary_location") or {}).get("source") or {}
        pubs.append({
            "title": w.get("title", "Untitled"),
            "authors": ", ".join(authors_list),
            "venue": venue.get("display_name", ""),
            "year": str(w.get("publication_year", "")),
            "citations": w.get("cited_by_count", 0),
            "url": w.get("doi") or w.get("id", "#")
        })

    with open("publications.json", "w", encoding="utf-8") as f:
        json.dump(pubs, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(pubs)} publications to publications.json")

if __name__ == "__main__":
    main()