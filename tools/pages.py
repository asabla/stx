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


def navigation(current, prefix=""):
    links = []
    for path, label in NAV.items():
        state = ' aria-current="page"' if path == current else ""
        links.append(f'<a href="{prefix}{path}"{state}>{label}</a>')

    return '<nav class="stx" aria-label="Documentation">' + "".join(links) + "</nav>"


def publish_spec():
    directory = OUT / "spec"
    source = directory / (RELEASE + ".html")
    downloads = {
        RELEASE + ".pdf": "PDF",
        PACKAGE: "Complete package",
        PACKAGE + ".sha256": "SHA-256",
        RELEASE + ".md": "Markdown",
        "examples/1.0/ocr-tests.zip": "OCR test kit",
    }
    links = [f'<a download href="{p}">{name}</a>' for p, name in downloads.items()]
    header = navigation("spec/index.html", "../")
    header += '<div class="downloads">' + "".join(links) + "</div>"

    html = source.read_text(encoding="utf-8")
    css = '<link rel="stylesheet" href="../site.css">'
    html = html.replace("</head>", css + "</head>", 1)
    html = html.replace("<body>", "<body>" + header, 1)
    (directory / "index.html").write_text(html, encoding="utf-8")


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
<title>{title} · STX 1.0</title><link rel="stylesheet" href="site.css"></head>
<body>{navigation(current)}<main class="guide">{body}</main></body></html>"""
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
    shutil.copy(ROOT / "docs/site.css", OUT)

    unpack_release()
    publish_spec()
    for source in (ROOT / "docs").glob("*.md"):
        publish_guide(source)

    for path in OUT.rglob("*.html"):
        Links(path).feed(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    build()
