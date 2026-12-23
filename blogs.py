import calendar
import re
import time

import feedparser

# name -> RSS address. Some addresses may change over time.
FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "Google AI": "https://blog.google/technology/ai/rss/",
    "Hugging Face Blog": "https://huggingface.co/blog/feed.xml",
    "NVIDIA": "https://developer.nvidia.com/blog/feed",
}


def clean(text, max_chars=200):
    # Remove HTML tags like <p> and <b>, keep the first 200 characters
    text = re.sub(r"<[^>]+>", "", text or "")
    return " ".join(text.split())[:max_chars]


def fetch(days=7):
    since = time.time() - days * 86400
    items = []

    for name, url in FEEDS.items():
        feed = feedparser.parse(url)  # download + read the XML

        if not feed.entries:
            print(f"[warning] {name}: no entries (maybe the address changed)")
            continue

        for entry in feed.entries:
            # The date as a time tuple (UTC). Some entries have none.
            date_tuple = entry.get("published_parsed") or entry.get("updated_parsed")
            if not date_tuple:
                continue
            if calendar.timegm(date_tuple) < since:  # too old
                continue

            items.append({
                "source": name,
                "title": entry.get("title", ""),
                "url": entry.get("link", ""),
                "summary": clean(entry.get("summary")),
                "popularity": 0,
                "details": f"official blog | date: {time.strftime('%Y-%m-%d', date_tuple)}",
            })
    return items


if __name__ == "__main__":
    for item in fetch():
        print(item["source"], "|", item["title"], "|", item["details"])
        print("  ", item["url"])