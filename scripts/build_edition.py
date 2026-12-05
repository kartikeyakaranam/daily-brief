"""Build one India-time news edition from publisher RSS feeds; standard library only."""

from __future__ import annotations

import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "editions.json"
IST = ZoneInfo("Asia/Kolkata")
SOURCES = {
    "India": [("The Indian Express", "https://indianexpress.com/section/india/feed/")],
    "World": [
        ("BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml"),
        ("The Indian Express", "https://indianexpress.com/section/world/feed/"),
    ],
    "Technology": [("The Indian Express", "https://indianexpress.com/section/technology/feed/")],
    "Business": [("The Indian Express", "https://indianexpress.com/section/business/feed/")],
}
PER_SECTION = 5


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean(value: str, limit: int) -> str:
    parser = PlainText()
    parser.feed(value or "")
    cleaned = re.sub(r"\s+", " ", unescape(" ".join(parser.parts))).strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def parse_rss(xml: bytes, source: str, now: datetime) -> list[dict]:
    root = ET.fromstring(xml)
    stories = []
    for item in root.findall(".//channel/item"):
        title = clean(item.findtext("title") or "", 180)
        url = (item.findtext("link") or "").strip()
        if not title or urlparse(url).scheme != "https":
            continue
        published = item.findtext("pubDate") or ""
        try:
            date = parsedate_to_datetime(published)
            if date.tzinfo is None:
                date = date.replace(tzinfo=timezone.utc)
            date = date.astimezone(timezone.utc)
        except (ValueError, TypeError, IndexError):
            continue
        if not now - timedelta(hours=42) <= date <= now + timedelta(hours=1):
            continue
        description = clean(item.findtext("description") or "", 240)
        if description == title:
            description = ""
        stories.append({"title": title, "summary": description, "url": url,
                        "source": source, "published": date.isoformat()})
    return stories


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "DailyBriefRSS/1.0 (+personal reading site)", "Accept": "application/rss+xml, application/xml, text/xml"})
    with urllib.request.urlopen(request, timeout=18) as response:
        return response.read(2_000_000)


def collect(now: datetime, fetcher=fetch) -> dict:
    sections = {}
    used = set()
    for name, feeds in SOURCES.items():
        stories = []
        for source, url in feeds:
            try:
                stories.extend(parse_rss(fetcher(url), source, now))
            except (OSError, ValueError, ET.ParseError) as exc:
                print(f"Feed unavailable: {source} / {name}: {exc}", file=sys.stderr)
        stories.sort(key=lambda story: story["published"], reverse=True)
        selected = []
        for story in stories:
            if story["url"] not in used:
                selected.append(story)
                used.add(story["url"])
            if len(selected) == PER_SECTION:
                break
        sections[name] = selected
    if not any(sections.values()):
        raise RuntimeError("No recent stories found; keep the last published edition.")
    return {"date": now.astimezone(IST).date().isoformat(), "updated": now.isoformat(), "sections": sections}


def main():
    now = datetime.now(timezone.utc)
    edition = collect(now)
    archive = []
    if OUT.exists():
        archive = json.loads(OUT.read_text(encoding="utf-8")).get("editions", [])
    archive = [item for item in archive if item.get("date") != edition["date"]]
    archive.insert(0, edition)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"editions": archive[:30]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published {edition['date']} with {sum(map(len, edition['sections'].values()))} stories")


if __name__ == "__main__":
    main()
