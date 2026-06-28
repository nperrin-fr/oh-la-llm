"""A minimal client for any OpenAI-compatible chat-completions endpoint.

No SDK, just urllib, so there's nothing to install. It speaks the same
`/v1/chat/completions` shape that OpenAI, Together, vLLM, Ollama, llama.cpp and
friends expose, so point it wherever you like with OPENAI_BASE_URL.

    export OPENAI_API_KEY=...
    export OPENAI_BASE_URL=https://api.together.xyz/v1   # or leave unset for OpenAI
    export OHLALLM_MODEL=gpt-4o-mini
"""

import json
import os
import urllib.error
import urllib.request


class LLMError(Exception):
    pass


def chat(messages, *, model=None, base_url=None, api_key=None,
         temperature=0, timeout=60):
    base_url = (base_url or os.environ.get("OPENAI_BASE_URL")
                or "https://api.openai.com/v1").rstrip("/")
    api_key = api_key or os.environ.get("OPENAI_API_KEY")
    model = model or os.environ.get("OHLALLM_MODEL") or "gpt-4o-mini"
    if not api_key:
        raise LLMError("no API key (set OPENAI_API_KEY)")

    payload = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }).encode()
    req = urllib.request.Request(
        base_url + "/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        raise LLMError(f"API error {e.code}: {body}")
    except urllib.error.URLError as e:
        raise LLMError(f"could not reach {base_url}: {e.reason}")

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        raise LLMError(f"unexpected response shape: {json.dumps(data)[:300]}")
