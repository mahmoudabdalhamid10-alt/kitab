# kitab

**A topic becomes a real ebook: outline, chapters, EPUB 3.**

Live demo: **https://mahmoudabdalhamid10-alt.github.io/kitab/**

Most ebook generators produce twelve chapters that repeat each other, because nothing decides what each
chapter is *for*. kitab fixes the skeleton first: ten distinct chapter jobs, a word budget per chapter,
and the beats the chapter has to cover. Then it writes, paginates, and exports an EPUB that opens in
Apple Books, Kindle and Calibre.

## What is real

- **Outline engine** (`src/outline.py`): ten chapter jobs in the order a short book works, bounded
  chapter counts (3-10) and word budgets (200-4000), per-chapter beats, validated tone vocabulary.
- **EPUB writer** (`src/epub.py`): mimetype stored first and uncompressed, `META-INF/container.xml`,
  OPF manifest and spine, nav document for the table of contents, escaped XHTML, zero dependencies.
- **Browser exporter** (`docs/app.js`): the download on the page is a real EPUB built in JavaScript,
  including a store-only ZIP writer with CRC32. Verified by reading the produced file back with
  Python's `zipfile`: first entry `mimetype`, stored, CRC valid.
- **Model path** (`src/llm.py`): one chat call per chapter with a JSON contract, empty-chapter
  rejection, retries, and a word budget carried from the outline.

## What is a stand-in

The prose on the demo page comes from a template writer that uses each chapter's job and beats. It reads
like a well-structured draft, not like a writer. No model is called and nothing leaves the page. With
`OPENAI_API_KEY` set, the same outline goes through `src/llm.py` and the export is unchanged.

## Run

```bash
pip install -r requirements.txt
python -m pytest -q                      # 10 tests
python -c "from src import outline, epub; o=outline.build('serving models on cpu','engineers','practical',6,400); \
ch=[{'title':c.title,'paragraphs':['A paragraph.']} for c in o.chapters]; \
print(epub.verify(epub.build_epub(o.as_dict(), ch, 'book.epub')))"
cd docs && python -m http.server 8000    # the studio
```

Deep link a filled book: `?write=1`

## Numbers

| Check | Value |
| --- | --- |
| Tests | 10 passing |
| Sample book (8 chapters, 900 words each) | 10 ZIP entries, 8 chapter documents, 8 nav entries |
| Browser EPUB, verified externally | first entry `mimetype`, stored, `application/epub+zip`, CRC valid |
| Demo prose | 8 chapters, ~1,330 words from templates |

## Design notes

**Outline before prose.** A chapter with a job ("the three things that actually go wrong") cannot
repeat the chapter before it. A chapter with a topic ("challenges") can, and usually does.

**The container is the product.** Anyone can generate text. A file that opens in a reader needs the
mimetype first and uncompressed, a spine in reading order, and a nav document; get any of those wrong
and the book silently fails on someone's device.

**Export is not a screenshot.** The page builds the same file the Python exporter builds, so what you
download is what the pipeline would ship.

## Limitations

- Template prose is a draft skeleton, not writing; it exists so the pipeline is testable without a key.
- No cover image generation, no ISBN, no print layout, no Arabic/RTL typography yet.
- Word budgets are targets, not guarantees; a model can overrun them and the exporter does not truncate.
- The EPUB is EPUB 3 only; older readers that need EPUB 2 will complain.

## Layout

```
src/outline.py   chapter jobs, budgets, beats
src/llm.py       per-chapter writer with a JSON contract
src/epub.py      EPUB 3 writer and verifier
tests/           outline bounds, container validity, escaping, writer contract
docs/            the studio: index.html, app.js (outline + writer + EPUB export), styles.css
```
