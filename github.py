from datetime import date, timedelta

import requests


def fetch(days=3, per_page=10):
    since = (date.today() - timedelta(days=days)).isoformat()

    url = "https://api.github.com/search/repositories"
    params = {
        "q": f"topic:llm created:>{since} stars:>20",
        "sort": "stars",
        "order": "desc",
        "per_page": per_page,
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    repos = response.json()["items"]

    # Convert each repo to the common format
    items = []
    for repo in repos:
        license_name = (repo["license"] or {}).get("spdx_id", "no license")
        items.append({
            "source": "GitHub",
            "title": repo["full_name"],
            "url": repo["html_url"],
            "summary": repo["description"] or "",
            "popularity": repo["stargazers_count"],
            "details": f"license: {license_name}",
        })
    return items


if __name__ == "__main__":
    for item in fetch():
        print(item["popularity"], "|", item["title"], "|", item["details"])
        print("  ", item["url"])