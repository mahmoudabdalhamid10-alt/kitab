"""Turn a topic and a brief into a book outline.

The outline is where an ebook generator usually fails: a model asked for "12 chapters about X" produces
twelve chapters that repeat each other. This module fixes the skeleton first - a job for each chapter,
a word budget, and the beats the chapter has to cover - and only then lets a writer fill it.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

TONES = {"practical": "direct, example-first, no filler",
         "friendly": "warm, second person, short sentences",
         "academic": "precise, hedged, cites mechanisms",
         "punchy": "short paragraphs, strong claims, concrete numbers"}

JOBS = [
    ("Why this matters now", "name the pain, who feels it, and what changes if it is solved"),
    ("The landscape", "what exists today, what it costs, where it breaks"),
    ("The core idea", "the one mechanism the rest of the book rests on"),
    ("How it works in practice", "a worked example from first step to result"),
    ("The hard parts", "the three things that actually go wrong, and the trade-offs"),
    ("Tools and setup", "what to install, configure, and check before starting"),
    ("Measuring success", "the numbers that tell you it worked, and the ones that lie"),
    ("Common mistakes", "patterns that look right and fail, with the fix"),
    ("A 30-day plan", "week by week, with a deliverable per week"),
    ("Where this goes next", "what changes in a year, and what to learn to stay ahead"),
]


@dataclass
class Chapter:
    number: int
    title: str
    job: str
    words: int
    beats: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {"number": self.number, "title": self.title, "job": self.job,
                "words": self.words, "beats": self.beats}


@dataclass
class Outline:
    topic: str
    audience: str
    tone: str
    chapters: list[Chapter]

    @property
    def total_words(self) -> int:
        return sum(c.words for c in self.chapters)

    def as_dict(self) -> dict:
        return {"topic": self.topic, "audience": self.audience, "tone": self.tone,
                "total_words": self.total_words,
                "chapters": [c.as_dict() for c in self.chapters]}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "chapter"


def _topic_words(topic: str) -> list[str]:
    stop = {"the", "a", "an", "of", "for", "and", "to", "in", "on", "with", "how", "why", "your"}
    return [w for w in re.findall(r"[a-z0-9']+", topic.lower()) if w not in stop]


def build(topic: str, audience: str = "practitioners", tone: str = "practical",
          chapter_count: int = 8, words_per_chapter: int = 900) -> Outline:
    topic = topic.strip()
    if len(topic) < 3:
        raise ValueError("topic is too short")
    if tone not in TONES:
        raise ValueError(f"unknown tone: {tone}")
    chapter_count = max(3, min(int(chapter_count), 10))
    words_per_chapter = max(200, min(int(words_per_chapter), 4000))

    key = " ".join(_topic_words(topic)) or topic.lower()
    chapters: list[Chapter] = []
    for i, (title, job) in enumerate(JOBS[:chapter_count], start=1):
        beats = [
            f"open with a concrete situation involving {key}",
            f"explain {job}",
            "give one worked example the reader can copy",
            "close with what the reader should do next",
        ]
        if i == 1:
            beats.insert(0, f"state who this book is for: {audience}")
        chapters.append(Chapter(number=i, title=title, job=job, words=words_per_chapter, beats=beats))
    return Outline(topic=topic, audience=audience, tone=tone, chapters=chapters)


def filename(outline: Outline) -> str:
    return f"{_slug(outline.topic)}.epub"
