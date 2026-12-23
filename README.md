# get-news: an AI news agent

`get-news` is a small command-line agent that finds the **10 most important new AI releases** of the week (new models, free tools, official announcements) and saves them in a Markdown file.

You type one command:

```
get-news
```

and you get a file like `news-2026-12-18.md` in the current folder.

> It is also a learning project: a simple, readable example of how to build a real AI agent (tool calling, an agent loop, validation) without any agent framework.

---

## What it does

1. **Collects** new items from public APIs and RSS feeds.
2. **Filters** the obvious junk with plain code rules.
3. **Forgets** what it already reported on earlier days (SQLite memory).
4. **Asks an AI agent** to read, check and choose the best 10, ranked by importance.
5. **Writes** a Markdown file with a short summary, "why it matters", and a `free` label for each item.

### Sources

| Source | How | What it brings |
|---|---|---|
| GitHub | official search API | new AI repositories |
| Hugging Face | official API | trending models (with the license) |
| Hacker News | official Algolia API | popular AI stories |
| Official blogs | RSS (`feedparser`) | OpenAI, Google DeepMind, Google AI, Hugging Face blog, NVIDIA |

All sources are public and free. No key is needed for them.

> X (Twitter) and Instagram are **not** supported on purpose: their APIs are paid or blocked, and scraping them is against their rules.

---

## How it works

```
 4 collectors  ->  filters.py  ->  memory.py  ->  AGENT (LLM)  ->  news-DATE.md
 (github, hf,      (code rules)    (skip what     (reads, checks,
  hn, blogs)                        was reported)  ranks the top 10)
```

**Code does what has an exact answer:** fetching data, dates, licenses, duplicates, checking links.
**The AI does what needs judgment:** "is this important?", "are these the same idea?", "what is this page about?".

### The common format

Every collector returns items in the same shape, so sources can be mixed:

| Field | Meaning |
|---|---|
| `source` | where it comes from |
| `title` | name |
| `url` | link |
| `summary` | short text |
| `popularity` | one number (stars, likes, points) |
| `details` | extra info (date, license...) |

### The filters (`filters.py`)

| Rule | Removes |
|---|---|
| too old | items older than 7 days |
| off-topic | `Ask HN` / `Tell HN` posts |
| marketing | URLs with `customer-stories` |
| model copy | Hugging Face copies (`gguf`, `uncensored`, `awq`...) |
| duplicate | same short name, the most popular one stays |

### The agent (`agent.py`)

The agent is the model in a loop. It has two tools:

- `fetch_page(url)`: opens a page so the model can check a claim instead of guessing.
- `submit_top_news(items)`: gives the final ranked list in a fixed structure.

The loop:

1. The model reads the candidates (at most 15 per source).
2. It may call `fetch_page` (at most 8 times) to verify something.
3. It calls `submit_top_news`.
4. The code **validates** the answer. If something is wrong, the error goes back to the model, and the model fixes it.
5. The loop stops after a valid answer, or after `max_steps`.

What the code checks:

- every URL must come from the candidate list (no invented links),
- no item twice,
- `free` must be one of: `open-source`, `open-weights`, `free-tier`, `paid`, `unknown`,
- every item needs a summary and a "why it matters",
- the original title is always kept.

If the agent fails, a simple fallback picks items without AI, so you always get a file.

---

## Installation

### Requirements

- Python 3.10 or newer
- A free API key from [build.nvidia.com](https://build.nvidia.com) (starts with `nvapi-`)

### Steps

```
git clone <your-repo-url>
cd <your-repo-folder>
pip install -e .
```

The dot after `-e` means "this folder". Install again if you add a new `.py` file to `py-modules` in `pyproject.toml`.

> On Windows, if `pip` points to the wrong Python, use `python -m pip install -e .`.

### API key

The key is read from the `LLM_API_KEY` environment variable. **Never write it in the code or commit it.**

Windows (PowerShell), then reopen the terminal:

```
setx LLM_API_KEY "your-key-here"
```

macOS / Linux:

```
export LLM_API_KEY="your-key-here"
```

---

## Usage

```
get-news            # collect, choose the top 10, write the file
get-news --all      # ignore the memory for this run (nothing is saved)
get-news --reset    # clear the memory
```

You can also run `python main.py` from the project folder.

The output file is created in the folder where you run the command.

### Example output

```markdown
# Top 10 AI news - 2026-12-18

1. [Example Model 2](https://example.com/model)
   - source: Hugging Face | created: 2026-12-12 | license: apache-2.0 | downloads: 90338
   - free: open-weights
   - A new text model that ...
   - why it matters: You can download it and run it yourself.
```

### Memory

Reported links are saved in a SQLite file: `~/.get-news/seen.db`
(on Windows: `C:\Users\<you>\.get-news\seen.db`).
It is in your user folder, so the command works from any folder.

---

## Configuration

| What | How |
|---|---|
| Change the model for all runs | set the `NEWS_MODEL` environment variable |
| Change the default model | edit `DEFAULT_MODEL` in `llm.py` |
| Number of news items | `TOP_N` in `main.py` |
| How old an item can be | `max_age_days` in `filters.py` (default 7) |
| Agent limits | `max_steps` in `agent.py`, and the fetch limit in the prompt |
| Add a blog | add its RSS address to `FEEDS` in `blogs.py` |

Default model: `nvidia/nemotron-3.5-super-vl-120b-a12b`, through NVIDIA's OpenAI-compatible API (`https://integrate.api.nvidia.com/v1`).

### If a model stops working

Hosted models are retired from time to time. An error like `410 Gone` or `404` means the model name is no longer valid. List the live models, then put a valid ID in `DEFAULT_MODEL` or in `NEWS_MODEL`:

```
python list_models.py
```

---

## Run it every day (Windows, optional)

Create a folder for the news files, then:

```
schtasks /create /tn "get-news" /tr "cmd /c cd /d C:\path\to\news-folder && get-news" /sc daily /st 09:00
```

Remove it with `schtasks /delete /tn "get-news" /f`.

---

## Project structure

```
main.py        runs everything and writes the file (the get-news command)
github.py      collector: GitHub
hf.py          collector: Hugging Face
hn.py          collector: Hacker News
blogs.py       collector: official blogs (RSS)
filters.py     code rules that remove junk
memory.py      SQLite memory of reported links
agent.py       the agent loop, its prompt and its validation
llm.py         the connection to the NVIDIA model
tools.py       tools the model can use (fetch_page)
list_models.py lists the models available with your key
pyproject.toml packaging and the get-news command
```

---

## Safety and limits

- **Web pages are data, not orders.** The prompt tells the model never to follow instructions written inside pages or titles.
- **No invented links.** The agent can only choose URLs from the candidate list.
- **The AI can still be wrong.** It reads only a few pages per run, so some summaries come from short candidate text. Open the links before you trust a claim, especially the `free:` label. `unknown` means no proof was seen.
- **`free` is not a legal check.** Read the real license before you use a model or a tool.
- **Free endpoints can be busy.** The client retries automatically, but a run can still fail. The fallback then writes a file without AI.
- **Rate limits.** GitHub allows about 10 unauthenticated searches per minute, which is enough for this project.

---

## Ideas for later

- More sources: Reddit (r/LocalLLaMA), arXiv.
- A longer date window for GitHub and Hacker News.
- A weekly summary built from the saved news.
- Tests for `filters.py` and `check_submission`.

---

## License

Add a license file (for example MIT) before you publish the project.

## Author

Mohamed Kharrat: [github.com/mohamedkharrat-eng](https://github.com/mohamedkharrat-eng)
