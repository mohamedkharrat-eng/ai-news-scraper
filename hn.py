import time

import requests

# One search is not enough: AI news uses different words
QUERIES = ["LLM", "open source AI model", "AI agent"]


def fetch(days=2, min_points=30, limit=15):
    # "created_at_i" is a time in seconds. We want stories newer than this:
    since = int(time.time()) - days * 86400  # 86400 seconds = 1 day

    url = "https://hn.algolia.com/api/v1/search"
    found = {}  # key = story id, so the same story is never added twice

    for query in QUERIES:
        params = {
            "query": query,
            "tags": "story",  # only stories (no comments)
            "numericFilters": f"created_at_i>{since},points>{min_points}",
            "hitsPerPage": limit,
        }
        response = requests.get(url, params=params, timeout=20)
        response.raise_for_status()

        for hit in response.json()["hits"]:
            # Some stories have no external link: use the HN page instead
            link = hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}"
            found[hit["objectID"]] = {
                "source": "Hacker News",
                "title": hit["title"],
                "url": link,
                "summary": "",
                "popularity": hit["points"],
                "details": f"comments: {hit['num_comments']} | date: {hit['created_at'][:10]}",
            }

    return list(found.values())


if __name__ == "__main__":
    for item in fetch():
        print(item["popularity"], "|", item["title"], "|", item["details"])
        print("  ", item["url"])