"""Write a real EPUB 3 from an outline and chapter bodies, with no third-party dependencies.

The container is the part people get wrong: mimetype must be the first entry and stored uncompressed,
the OPF spine defines reading order, and the nav document is what readers use for the table of contents.
"""
from __future__ import annotations

import html
import zipfile
from pathlib import Path

CSS = """body{font-family:Georgia,serif;line-height:1.6;margin:6% 8%}
h1{font-size:1.5em;line-height:1.2;margin:0 0 1.2em}
p{text-indent:1.2em;margin:0 0 .7em}
p.first{text-indent:0}
nav ol{list-style:none;padding-left:0}
nav li{margin:.4em 0}"""

CONTAINER = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>"""


def _xhtml(title: str, body: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en">
<head><meta charset="utf-8"/><title>{html.escape(title)}</title>
<link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
{body}
</body></html>"""


def build_epub(outline: dict, chapters: list[dict], path, author: str = "kitab"):
    if not chapters:
        raise ValueError("no chapters to write")
    if len(chapters) != len(outline["chapters"]):
        raise ValueError("chapter count does not match the outline")

    path = Path(path)
    title = outline["topic"]
    files = [("OEBPS/style.css", CSS)]
    nav_items = []
    for i, ch in enumerate(chapters, start=1):
        body = [f"<h1>{html.escape(ch['title'])}</h1>"]
        for j, para in enumerate(ch["paragraphs"]):
            cls = ' class="first"' if j == 0 else ""
            body.append(f"<p{cls}>{html.escape(para)}</p>")
        files.append((f"OEBPS/ch{i:02d}.xhtml", _xhtml(ch["title"], "\n".join(body))))
        nav_items.append(f'      <li><a href="ch{i:02d}.xhtml">{html.escape(ch["title"])}</a></li>')

    files.append(("OEBPS/nav.xhtml", _xhtml("Contents",
        '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>\n' + "\n".join(nav_items) + "\n</ol></nav>")))
    files.append(("OEBPS/title.xhtml", _xhtml(title,
        f'<h1>{html.escape(title)}</h1><p class="first">For {html.escape(outline["audience"])}.</p>')))

    manifest = ['    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                '    <item id="css" href="style.css" media-type="text/css"/>',
                '    <item id="title" href="title.xhtml" media-type="application/xhtml+xml"/>']
    spine = ['    <itemref idref="title"/>']
    for i in range(1, len(chapters) + 1):
        manifest.append(f'    <item id="ch{i:02d}" href="ch{i:02d}.xhtml" media-type="application/xhtml+xml"/>')
        spine.append(f'    <itemref idref="ch{i:02d}"/>')

    opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="bookid">urn:uuid:kitab-{abs(hash(title)) % 10**12}</dc:identifier>
    <dc:title>{html.escape(title)}</dc:title>
    <dc:language>en</dc:language>
    <dc:creator>{html.escape(author)}</dc:creator>
    <meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
  </metadata>
  <manifest>
{chr(10).join(manifest)}
  </manifest>
  <spine>
{chr(10).join(spine)}
  </spine>
</package>"""
    files.append(("OEBPS/content.opf", opf))

    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", CONTAINER, compress_type=zipfile.ZIP_DEFLATED)
        for name, content in files:
            z.writestr(name, content, compress_type=zipfile.ZIP_DEFLATED)
    return path


def verify(path) -> dict:
    path = Path(path)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        info = z.getinfo("mimetype")
        mimetype = z.read("mimetype").decode()
        opf = z.read("OEBPS/content.opf").decode()
        nav = z.read("OEBPS/nav.xhtml").decode()
        chapters = [n for n in names if n.startswith("OEBPS/ch") and n.endswith(".xhtml")]
    return {"first_entry": names[0], "mimetype_stored": info.compress_type == zipfile.ZIP_STORED,
            "mimetype_value": mimetype, "has_opf": "<spine>" in opf,
            "nav_entries": nav.count("<li>"), "chapters": len(chapters), "entries": len(names)}
