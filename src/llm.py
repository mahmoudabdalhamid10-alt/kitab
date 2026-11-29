"""The real writing path: a chat model per chapter, with a strict contract and a word budget.

No key ships with this repository, so the browser demo writes from templates and says so.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"


def _system(tone_desc: str) -> str:
    return ("You write book chapters. Return only JSON: {\"title\": string, \"paragraphs\": [string, ...]}. "
            "Paragraphs are 2-5 sentences. No headings inside paragraphs, no markdown, no lists. "
            f"Voice: {tone_desc}. Never pad. If a beat cannot be supported, say what is missing instead of inventing.")


def write_chapter(chapter: dict, tone_desc: str, api_key: str | None = None,
                  model: str | None = None, base_url: str | None = None, retries: int = 2) -> dict:
    key = api_key or os.environ.get("OPENAI_API_KEY", "")
    if not key:
        raise RuntimeError("no API key: set OPENAI_API_KEY or pass api_key")
    model = model or os.environ.get("WRITER_MODEL", DEFAULT_MODEL)
    base = (base_url or os.environ.get("WRITER_BASE_URL", DEFAULT_BASE)).rstrip("/")
    user = (f"Chapter {chapter['number']}: {chapter['title']}\nJob: {chapter['job']}\n"
            f"Target length: about {chapter['words']} words.\nBeats to cover:\n"
            + "\n".join(f"- {b}" for b in chapter.get("beats", [])))
    body = json.dumps({"model": model, "temperature": 0.6, "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": _system(tone_desc)},
                                    {"role": "user", "content": user}]}).encode()
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(f"{base}/chat/completions", data=body, method="POST",
                                         headers={"content-type": "application/json",
                                                  "authorization": f"Bearer {key}"})
            with urllib.request.urlopen(req, timeout=90) as r:
                payload = json.loads(r.read().decode())
            content = json.loads(payload["choices"][0]["message"]["content"])
            paragraphs = [p.strip() for p in content.get("paragraphs", []) if p.strip()]
            if not paragraphs:
                raise ValueError("empty chapter")
            return {"title": content.get("title") or chapter["title"], "paragraphs": paragraphs}
        except (urllib.error.URLError, KeyError, ValueError, json.JSONDecodeError) as exc:
            last = exc
            time.sleep(0.7 * (attempt + 1))
    raise RuntimeError(f"chapter write failed after {retries + 1} attempts: {last}")
