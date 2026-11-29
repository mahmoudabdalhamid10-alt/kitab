import pytest

from src import outline


def test_outline_has_distinct_jobs():
    o = outline.build("serving ML models on CPU", "backend engineers", "practical", 8, 900)
    jobs = [c.job for c in o.chapters]
    assert len(jobs) == len(set(jobs)) == 8
    assert o.total_words == 8 * 900
    assert o.chapters[0].beats[0].startswith("state who this book is for")


def test_bounds_enforced():
    o = outline.build("topic", chapter_count=40, words_per_chapter=99999)
    assert len(o.chapters) == 10
    assert o.chapters[0].words == 4000


def test_validation():
    with pytest.raises(ValueError):
        outline.build("x")
    with pytest.raises(ValueError):
        outline.build("a real topic", tone="shouty")


def test_filename_is_clean():
    o = outline.build("Serving ML models: a field guide")
    assert outline.filename(o).endswith(".epub")
    assert ":" not in outline.filename(o) and " " not in outline.filename(o)
