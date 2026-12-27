"""Stage the approved release and repository guides for a project-relative site."""

import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from zipfile import ZipFile

import markdown

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_site"
RELEASE = "STX-1.0-Specification"
PACKAGE = RELEASE + "-Package.zip"
NAV = {
    "index.html": "STX",
    "spec/index.html": "Specification",
    "tutorial.html": "Tutorial",
    "how-to.html": "How-to",
    "reference.html": "ABI reference",
    "explanation.html": "Explanation",
    "publishing.html": "Publishing",
}


def verify(data, expected, name):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch: {name}")


def unpack_release():
    source = ROOT / "spec" / PACKAGE
    checksum = source.with_suffix(".zip.sha256")
    verify(source.read_bytes(), checksum.read_text().split()[0], PACKAGE)

    target = OUT / "spec"
    target.mkdir()
    shutil.copy(source, target)
    shutil.copy(checksum, target)

    with ZipFile(source) as archive:
        manifest = archive.read("SHA256SUMS.txt").decode()
        for line in manifest.splitlines():
            digest, name = line.split("  ", 1)
            data = archive.read(name)
            verify(data, digest, name)
            destination = (target / name).resolve()
            if not destination.is_relative_to(target):
                raise ValueError(name)

            destination.parent.mkdir(exist_ok=True, parents=True)
            destination.write_bytes(data)


def menu(label, content, css_class):
    return (
        f'<details class="menu {css_class}"><summary>{label}</summary>'
        f'<div class="popover">{content}</div></details>'
    )


def navigation(current, prefix=""):
    links = []
    for path, label in NAV.items():
        state = ' aria-current="page"' if path == current else ""
        links.append(f'<a href="{prefix}{path}"{state}>{label}</a>')

    docs = "".join(links[1:])
    mobile = menu("Menu", docs, "mobile-nav")
    return f"""
    <a class="skip" href="#main">Skip to content</a>
    <header class="masthead">
      <nav class="bar" aria-label="Documentation">
        <a class="logo" href="{prefix}index.html">
          <svg width="29" height="32" viewBox="0 0 29 32" aria-hidden="true">
            <path fill="#ad9aff" d="M0 22l14-7 14 7-14 8z"/>
            <path fill="#8462f3" d="M0 16l14-7 14 7-14 8z"/>
            <path fill="#5b34d4" d="M0 10l14-7 14 7-14 8z"/>
          </svg>STX
        </a>
        <div class="wide-nav">{docs}</div>
        <a class="github" href="https://github.com/asabla/stx">GitHub
          <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
            <path d="M2 12L12 2M3 2H12V11" stroke="currentColor" stroke-width="1.6" fill="none"/>
          </svg>
        </a>
        {mobile}
      </nav>
    </header>"""


def section_index(article):
    chapters = []
    sections = re.findall(r'<section id="([\w-]+)"[^>]*>(.*?)</section>', article, re.S)
    for number, (anchor, section) in enumerate(sections, 1):
        title = (
            "Overview"
            if anchor == "overview"
            else section.split("<h2>")[1].split("</h2>")[0]
        )
        chapters.append(f'<a href="#{anchor}"><span>{number:02}</span>{title}</a>')

    if len(chapters) != 16:
        raise ValueError("Check the chapter index against the approved STX edition.")
    return (
        '<nav class="chapters" aria-label="Specification contents">'
        + "".join(chapters)
        + "</nav>"
    )


def downloads():
    files = {
        PACKAGE: "Complete package · ZIP",
        PACKAGE + ".sha256": "SHA-256 checksum",
        RELEASE + ".md": "Markdown source",
        "examples/1.0/ocr-tests.zip": "OCR test kit",
    }
    links = "".join(f'<a download href="{p}">{name}</a>' for p, name in files.items())
    alternate = menu("More downloads", links, "download-menu")
    return f"""
    <div class="downloads">
      <a class="primary" download href="{RELEASE}.pdf">
        <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true">
          <path d="M9 2V12M5 8L9 12L13 8M2 12V16H16V12" stroke="currentColor"
                stroke-width="1.6" stroke-linejoin="round" fill="none"/>
        </svg>Download PDF
      </a>
      {alternate}
    </div>"""


def reader(article):
    chapters = section_index(article)
    label = 'Contents <span class="current-title">Overview</span>'
    mobile = menu(label, chapters, "mobile-contents")
    article = article.replace('<details open="open">', "<details>")
    article = article.replace(
        '<div class="facts">', downloads() + '<div class="facts">', 1
    )

    return f"""
    <div class="reader">
      <aside class="sidebar"><div class="toc-label">Contents</div>{chapters}</aside>
      {mobile}
      {article}
    </div>"""


def publish_spec():
    directory = OUT / "spec"
    source = directory / (RELEASE + ".html")
    html = source.read_text(encoding="utf-8")

    # The offline edition has global styles for a different navigation layout.
    head, body = html.split("<body>")
    head = re.sub(r"<style>.*?</style>", "", head, flags=re.S)
    assets = '<link rel="stylesheet" href="../site.css"><script defer src="../reader.js"></script>'
    head = head.replace("</head>", assets + "</head>")

    article, scripts = body.split("</main>")
    header = navigation("spec/index.html", "../")
    page = head + "<body>" + header + reader(article + "</main>") + scripts
    (directory / "index.html").write_text(page, encoding="utf-8")


def publish_guide(source):
    current = source.stem + ".html"
    content = source.read_text(encoding="utf-8")
    body = markdown.markdown(content, extensions=["fenced_code", "tables"])
    body = re.sub(r'href="([a-z-]+)\.md"', r'href="\1.html"', body)
    body = body.replace('href="../spec/', 'href="spec/')
    title = NAV[current]

    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · STX 1.0</title><link rel="stylesheet" href="site.css">
<script defer src="reader.js"></script></head>
<body>{navigation(current)}<main id="main" class="guide">{body}</main></body></html>"""
    (OUT / current).write_text(html, encoding="utf-8")


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in {"href", "src"} or not value:
                continue

            link = urlsplit(value)
            if link.scheme or link.netloc or not link.path:
                continue

            target = (self.path.parent / link.path).resolve()
            if not target.is_relative_to(OUT) or not target.is_file():
                raise ValueError(f"{self.path}: broken link {value}")


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").touch()
    for asset in ("site.css", "reader.js", "layers.svg"):
        shutil.copy(ROOT / "docs" / asset, OUT)

    unpack_release()
    publish_spec()
    for source in (ROOT / "docs").glob("*.md"):
        publish_guide(source)

    for path in OUT.rglob("*.html"):
        Links(path).feed(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    build()
