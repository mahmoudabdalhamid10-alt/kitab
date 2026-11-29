import json

import pytest

from src import llm


def test_no_key_raises():
    with pytest.raises(RuntimeError):
        llm.write_chapter({"number": 1, "title": "T", "job": "J", "words": 300, "beats": []}, "direct")


def test_parses_and_strips(monkeypatch):
    payload = {"choices": [{"message": {"content": json.dumps(
        {"title": "Real title", "paragraphs": ["  a  ", "", "b"]})}}]}

    class R:
        def read(self): return json.dumps(payload).encode()
        def __enter__(self): return self
        def __exit__(self, *a): return False

    monkeypatch.setattr(llm.urllib.request, "urlopen", lambda *a, **k: R())
    out = llm.write_chapter({"number": 1, "title": "T", "job": "J", "words": 300, "beats": ["x"]}, "direct", api_key="k")
    assert out["title"] == "Real title"
    assert out["paragraphs"] == ["a", "b"]


def test_empty_chapter_is_an_error(monkeypatch):
    payload = {"choices": [{"message": {"content": json.dumps({"paragraphs": []})}}]}

    class R:
        def read(self): return json.dumps(payload).encode()
        def __enter__(self): return self
        def __exit__(self, *a): return False

    monkeypatch.setattr(llm.urllib.request, "urlopen", lambda *a, **k: R())
    monkeypatch.setattr(llm.time, "sleep", lambda *_: None)
    with pytest.raises(RuntimeError):
        llm.write_chapter({"number": 1, "title": "T", "job": "J", "words": 300, "beats": []}, "direct", api_key="k", retries=0)
