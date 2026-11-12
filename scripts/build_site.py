#!/usr/bin/env python3
"""Assemble the publishable site in _site/.

Only the files the website needs are copied, so docs, tooling and unused
source images are not published. The working tree is left untouched.

    python scripts/build_site.py            # then serve _site/ to preview

Environment (both optional; set by the deploy workflow):
    GOOGLE_MAPS_API_KEY   replaces __GOOGLE_MAPS_API_KEY__ in index.html
    SITE_VERSION          replaces __VERSION__ (cache busting); default "dev"

Standard library only.
"""

import datetime
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

ROOT_FILES = ["CNAME", "robots.txt", "sitemap.xml", "image-sitemap.xml"]
ASSET_DIRS = ["css", "js", "fonts", "images"]
# Originals that no page references
SKIP_FILES = {"images/ladies.jpeg", "images/logo.svg"}
SKIP_NAMES = {"desktop.ini", "Thumbs.db", ".DS_Store"}


def copy(relative):
    target = OUT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / relative, target)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    pages = sorted(p.relative_to(ROOT) for p in ROOT.glob("*.html"))
    pages += sorted(p.relative_to(ROOT) for p in ROOT.glob("*/index.html") if p.parent.name not in {"_site", "docs", "src", "scripts", "node_modules"})
    for page in pages:
        copy(page)
    for name in ROOT_FILES:
        copy(Path(name))
    for directory in ASSET_DIRS:
        for path in sorted((ROOT / directory).rglob("*")):
            relative = path.relative_to(ROOT)
            if path.is_file() and path.name not in SKIP_NAMES and relative.as_posix() not in SKIP_FILES:
                copy(relative)

    today = datetime.datetime.now(datetime.timezone.utc)
    version = os.environ.get("SITE_VERSION", "dev")
    api_key = os.environ.get("GOOGLE_MAPS_API_KEY", "")

    for page in pages:
        path = OUT / page
        html = path.read_text(encoding="utf-8")
        html = html.replace("__VERSION__", version)
        html = re.sub(r"&copy; \d{4}", f"&copy; {today.year}", html)
        if api_key:
            html = html.replace("__GOOGLE_MAPS_API_KEY__", api_key)
        path.write_text(html, encoding="utf-8", newline="\n")

    sitemap = OUT / "sitemap.xml"
    xml = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{today:%Y-%m-%d}</lastmod>", sitemap.read_text(encoding="utf-8"))
    sitemap.write_text(xml, encoding="utf-8", newline="\n")

    size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"Built _site: {len(pages)} pages, {size / 1_048_576:.1f} MB")


if __name__ == "__main__":
    main()
