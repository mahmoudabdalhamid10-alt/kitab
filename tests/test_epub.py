import zipfile

import pytest

from src import epub, outline


def _book(n=4):
    o = outline.build("serving models on cpu", "engineers", "practical", n, 300).as_dict()
    chapters = [{"title": c["title"], "paragraphs": ["One paragraph.", "Two <b>escaped</b> & fine."]}
                for c in o["chapters"]]
    return o, chapters


def test_epub_is_valid_container(tmp_path):
    o, chapters = _book()
    p = epub.build_epub(o, chapters, tmp_path / "book.epub")
    v = epub.verify(p)
    assert v["first_entry"] == "mimetype"
    assert v["mimetype_stored"] is True
    assert v["mimetype_value"] == "application/epub+zip"
    assert v["has_opf"] is True
    assert v["chapters"] == 4
    assert v["nav_entries"] == 4


def test_html_is_escaped(tmp_path):
    o, chapters = _book(3)
    p = epub.build_epub(o, chapters, tmp_path / "b.epub")
    with zipfile.ZipFile(p) as z:
        ch = z.read("OEBPS/ch01.xhtml").decode()
    assert "&lt;b&gt;escaped&lt;/b&gt;" in ch
    assert "<b>escaped</b>" not in ch


def test_mismatch_rejected(tmp_path):
    o, chapters = _book(4)
    with pytest.raises(ValueError):
        epub.build_epub(o, chapters[:2], tmp_path / "x.epub")
    with pytest.raises(ValueError):
        epub.build_epub(o, [], tmp_path / "y.epub")
