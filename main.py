import sys
from datetime import date
from pathlib import Path

import agent
import blogs
import filters
import github
import hf
import hn
import memory

SOURCES = [
    ("GitHub", github),
    ("Hugging Face", hf),
    ("Hacker News", hn),
    ("Official blogs", blogs),
]
TOP_N = 10


def collect(use_memory=True):
    # Input: use_memory (True or False)
    # Output: dict {source name: filtered list of items, best popularity first}
    all_items = {}
    for name, module in SOURCES:
        try:
            items = module.fetch()
            print(f"{name}: {len(items)} items")
            items = filters.clean(items)
            if use_memory:
                items = memory.filter_new(items)
            print(f"  kept: {len(items)}")
        except Exception as error:
            print(f"{name}: FAILED ({error})")
            items = []
        all_items[name] = items
    return all_items


def pick_top(all_items, n=TOP_N):
    # Simple fallback (no AI): take the best item of each source in turn
    # Input: dict from collect(), n (number)
    # Output: list of up to n items
    lists = [list(items) for items in all_items.values()]
    chosen = []
    seen_urls = set()

    while len(chosen) < n and any(lists):
        for source_list in lists:
            if len(chosen) >= n:
                break
            if source_list:
                item = source_list.pop(0)
                if item["url"] not in seen_urls:
                    seen_urls.add(item["url"])
                    chosen.append(item)
    return chosen


def choose_top(all_items, n=TOP_N):
    # Input: dict from collect(), n (number)
    # Output: list of up to n items (from the agent, or from the fallback)
    candidates = agent.shortlist(all_items)
    if not candidates:
        return []
    print(f"\nAgent starts with {len(candidates)} candidates")
    try:
        top = agent.run_agent(candidates, n)
    except Exception as error:
        print(f"Agent failed: {error}")
        top = None
    if not top:
        print("Using the simple picking instead")
        return pick_top(all_items, n)
    return top


def write_file(items):
    # Input: the list of chosen items
    # Output: the path of the created Markdown file
    path = Path.cwd() / f"news-{date.today()}.md"
    lines = [f"# Top {len(items)} AI news - {date.today()}", ""]
    for number, item in enumerate(items, start=1):
        lines.append(f"{number}. [{item['title']}]({item['url']})")
        lines.append(f"   - source: {item['source']} | {item['details']}")
        if item.get("free"):
            lines.append(f"   - free: {item['free']}")
        if item["summary"]:
            lines.append(f"   - {item['summary']}")
        if item.get("why"):
            lines.append(f"   - why it matters: {item['why']}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main():
    if "--reset" in sys.argv:
        memory.reset()
        print("Memory cleared.")
        return

    use_memory = "--all" not in sys.argv
    all_items = collect(use_memory)
    top = choose_top(all_items)

    if not top:
        print("\nNo new items today. No file written.")
        return

    path = write_file(top)
    if use_memory:
        memory.mark_reported(top)  # saved only after the file was written
    print(f"\nSaved {len(top)} items to {path}")


if __name__ == "__main__":
    main()