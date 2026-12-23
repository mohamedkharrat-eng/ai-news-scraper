import re
from datetime import date, timedelta

BAD_TITLE_START = ("ask hn", "tell hn")
BAD_URL_PARTS = ("customer-stories", "customer-story")
COPY_WORDS = ("gguf", "uncensored", "abliterated", "awq", "gptq", "mlx", "quantized")


def is_old(item, max_age_days):
    # Look for a date like 2026-12-12 inside the "details" text
    match = re.search(r"\d{4}-\d{2}-\d{2}", item["details"])
    if not match:
        return False  # no date found: keep the item
    limit = date.today() - timedelta(days=max_age_days)
    return date.fromisoformat(match.group()) < limit


def is_off_topic(item):
    return item["title"].lower().startswith(BAD_TITLE_START)


def is_marketing(item):
    return any(part in item["url"] for part in BAD_URL_PARTS)


def is_copy(item):
    title = item["title"].lower()
    return item["source"] == "Hugging Face" and any(w in title for w in COPY_WORDS)


def duplicate_key(item):
    short_name = item["title"].lower().split("/")[-1]
    return re.sub(r"[^a-z0-9]", "", short_name)


def clean(items, max_age_days=7):
    # Input: list of items, and the maximum age in days (a number)
    # Output: the filtered list (best popularity first)
    rules = [
        ("too old", lambda i: is_old(i, max_age_days)),
        ("off-topic", is_off_topic),
        ("marketing", is_marketing),
        ("model copy", is_copy),
    ]
    removed = {name: 0 for name, _ in rules}
    removed["duplicate"] = 0

    kept = []
    seen_keys = set()
    # Best popularity first, so the best item of a duplicate group is kept
    for item in sorted(items, key=lambda i: i["popularity"], reverse=True):
        reason = next((name for name, rule in rules if rule(item)), None)
        if reason:
            removed[reason] += 1
            continue
        key = duplicate_key(item)
        if key in seen_keys:
            removed["duplicate"] += 1
            continue
        seen_keys.add(key)
        kept.append(item)

    print("  removed:", {k: v for k, v in removed.items() if v})
    return kept