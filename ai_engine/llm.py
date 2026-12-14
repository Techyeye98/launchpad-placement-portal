"""One place to talk to the LLM. Switch LLM_PROVIDER in .env (ollama | gemini | groq), no code change.
Plain HTTP with `requests` (no LangChain) so the web app stays light. Tests swap the model with set_fake()."""
import json
import os
import re

import requests

_fake = None
TIMEOUT = 90


def set_fake(fn):
    """Tests: fn(prompt, system) -> str replaces the real model. None switches back."""
    global _fake
    _fake = fn


def provider():
    return os.getenv("LLM_PROVIDER", "ollama").lower()


def _model():
    p = provider()
    return {"ollama": os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            "gemini": os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            "groq": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")}.get(p, "?")


def model_name():
    return "fake (tests)" if _fake else f"{provider()} · {_model()}"


def ask(prompt, system="", temperature=0.3):
    """Send one prompt, get plain text back. Raises on network/API errors (callers have fallbacks)."""
    if _fake:
        return _fake(prompt, system)
    p = provider()
    if p == "ollama":
        r = requests.post(os.getenv("OLLAMA_BASE_URL", "http://localhost:11434") + "/api/chat", timeout=TIMEOUT, json={
            "model": _model(), "stream": False, "options": {"temperature": temperature},
            "messages": ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        out = r.json()["message"]["content"]
    elif p == "gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{_model()}:generateContent"
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": {"temperature": temperature}}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        r = requests.post(url, json=body, timeout=TIMEOUT,
                          headers={"x-goog-api-key": os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")})
        r.raise_for_status()
        out = "".join(part.get("text", "") for part in r.json()["candidates"][0]["content"]["parts"])
    elif p == "groq":
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=TIMEOUT,
                          headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY', '')}"},
                          json={"model": _model(), "temperature": temperature, "messages":
                                ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        out = r.json()["choices"][0]["message"]["content"]
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {p}")
    return re.sub(r"<think>.*?</think>", "", out, flags=re.S).strip()


def parse_json(text):
    """Pull the first JSON object/array out of a model reply (models add ``` fences or extra words)."""
    text = re.sub(r"```(?:json)?", "", text or "")
    starts = [i for i in (text.find("{"), text.find("[")) if i != -1]
    if not starts:
        raise ValueError("No JSON in model reply")
    start = min(starts)
    end = text.rfind("}" if text[start] == "{" else "]")
    return json.loads(text[start:end + 1])


def ask_json(prompt, system=""):
    return parse_json(ask(prompt, (system + "\n" if system else "") + "Reply with valid JSON only, no extra text.", 0.2))
