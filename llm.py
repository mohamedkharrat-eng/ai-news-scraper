import os

from openai import OpenAI

BASE_URL = "https://integrate.api.nvidia.com/v1"
DEFAULT_MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"  # backup: nvidia/nemotron-3.5-lightning-30b-a3b


def _client():
    api_key = os.environ.get("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is not set. Use setx, then reopen the terminal.")
    return OpenAI(base_url=BASE_URL, api_key=api_key, max_retries=5, timeout=120)


def chat(messages, tools=None, model=None):
    # Input: messages (list of dicts), tools (list, optional), model (text, optional)
    # Output: the message of the model (has .content and .tool_calls)
    model = model or os.environ.get("NEWS_MODEL") or DEFAULT_MODEL
    options = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 4096,
    }
    if tools:
        options["tools"] = tools
    response = _client().chat.completions.create(**options)
    return response.choices[0].message


def ask(prompt, system="You are a helpful assistant.", model=None):
    # Input: prompt (text), system (text), model (text, optional)
    # Output: the answer of the model (text)
    message = chat(
        [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        model=model,
    )
    return message.content


if __name__ == "__main__":
    print(ask("Explain in 2 simple sentences what an AI agent is."))