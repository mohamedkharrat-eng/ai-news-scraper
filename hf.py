import requests


def get_license(tags):
    # Input: tags (list of text, like ["license:apache-2.0", "text-generation"])
    # Output: the license name (text), or "unknown"
    for tag in tags or []:
        if tag.startswith("license:"):
            return tag.split(":", 1)[1]
    return "unknown"


def fetch(limit=20):
    url = "https://huggingface.co/api/models"
    params = {
        "sort": "trendingScore",
        "limit": limit,
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    models = response.json()

    items = []
    for m in models:
        created = (m.get("createdAt") or "")[:10]
        license_name = get_license(m.get("tags"))
        items.append({
            "source": "Hugging Face",
            "title": m["id"],
            "url": f"https://huggingface.co/{m['id']}",
            "summary": m.get("pipeline_tag") or "",
            "popularity": m.get("likes", 0),
            "details": f"created: {created} | license: {license_name} | downloads: {m.get('downloads', 0)}",
        })
    return items


if __name__ == "__main__":
    for item in fetch():
        print(item["popularity"], "|", item["title"], "|", item["details"])
        print("  ", item["url"])