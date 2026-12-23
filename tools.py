import re

import requests


def fetch_page(url, max_chars=4000):
    # Input: url (text), max_chars (number)
    # Output: the text of the page, cut to max_chars (text)
    try:
        response = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0 (ai-news-scraper)"},
        )
        response.raise_for_status()
    except requests.RequestException as error:
        # Return the error as text, so the model can read it and react
        return f"ERROR: could not fetch the page ({error})"

    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", response.text)  # remove scripts/styles
    text = re.sub(r"<[^>]+>", " ", text)                                      # remove HTML tags
    text = " ".join(text.split())                                             # clean spaces
    return text[:max_chars]


# The description of the tool, in the format the API expects
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_page",
            "description": (
                "Download a web page and return its text (first 4000 characters). "
                "Use it to check what a project or an announcement really says."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Full URL starting with https://",
                    }
                },
                "required": ["url"],
            },
        },
    }
]


def run_tool(name, arguments):
    # Input: name (text), arguments (dict)
    # Output: the result of the tool (text)
    if name == "fetch_page":
        return fetch_page(**arguments)
    return f"ERROR: unknown tool '{name}'"