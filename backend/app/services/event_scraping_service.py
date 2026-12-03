from __future__ import annotations

import asyncio
import hashlib
import html
import ipaddress
import os
import re
import socket
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ..models import Location, ScrapeResult, TimelineEvent
from ..models import MAX_YEAR, MIN_YEAR
from .event_service import EventService

MAX_FEEDS = 20
MAX_FEED_BYTES = 2_000_000
MAX_ENTRIES_PER_FEED = 100


class NoEventFeedsConfigured(RuntimeError):
    """Raised when EVENT_FEED_URLS is empty."""


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _plain_text(value: str) -> str:
    parser = _TextExtractor()
    parser.feed(value)
    return re.sub(r"\s+", " ", html.unescape(" ".join(parser.parts))).strip()


def _validate_public_https_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("feed URLs must use HTTPS and must not contain credentials")
    try:
        address = ipaddress.ip_address(parsed.hostname)
        addresses = [address]
    except ValueError:
        addresses = [
            ipaddress.ip_address(item[4][0])
            for item in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
        ]
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("feed host must resolve to a public IP address")
    return url


class _PublicRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req: Request, fp: Any, code: int, msg: str, headers: Any, newurl: str):
        _validate_public_https_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _fetch_feed(url: str, timeout: float) -> bytes:
    _validate_public_https_url(url)
    request = Request(url, headers={"User-Agent": "UniverseDigitalTwin/1.0 (+event-feed-importer)"})
    opener = build_opener(_PublicRedirectHandler())
    with opener.open(request, timeout=timeout) as response:
        body = response.read(MAX_FEED_BYTES + 1)
    if len(body) > MAX_FEED_BYTES:
        raise ValueError("feed exceeds the 2 MB size limit")
    return body


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].split(":")[-1].lower()


def _child_text(element: ET.Element, names: set[str]) -> str:
    for child in element.iter():
        if child is element:
            continue
        if _local_name(child.tag) in names:
            value = " ".join(child.itertext()).strip()
            if value:
                return value
    return ""


def _entry_link(element: ET.Element) -> str:
    for child in element.iter():
        if _local_name(child.tag) == "link":
            href = child.attrib.get("href")
            value = href or " ".join(child.itertext()).strip()
            if value:
                return value
    return ""


def _parse_date(value: str) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _events_from_feed(feed_url: str, body: bytes) -> tuple[list[TimelineEvent], int]:
    root = ET.fromstring(body)
    feed_title = _child_text(root, {"title"}) or urlsplit(feed_url).hostname or "Online source"
    entries = [element for element in root.iter() if _local_name(element.tag) in {"item", "entry"}]
    events: list[TimelineEvent] = []
    skipped = 0
    for item in entries[:MAX_ENTRIES_PER_FEED]:
        title = _plain_text(_child_text(item, {"title"}))[:180]
        published = _parse_date(_child_text(item, {"pubdate", "published", "updated", "date"}))
        link = _entry_link(item)
        if not title or published is None or not MIN_YEAR <= published.year <= MAX_YEAR:
            skipped += 1
            continue
        source_url = link if urlsplit(link).scheme in {"http", "https"} else feed_url
        description = _plain_text(_child_text(item, {"description", "summary", "encoded", "content"}))[:1800]
        tags = ["scraped", "humanity"]
        for category in item.iter():
            if _local_name(category.tag) == "category":
                value = _plain_text(category.attrib.get("term", "") or " ".join(category.itertext()))
                if value and value not in tags:
                    tags.append(value[:48])
        event_id = hashlib.sha256(source_url.encode("utf-8")).hexdigest()[:16]
        events.append(
            TimelineEvent(
                id=f"evt-web-{event_id}",
                year=published.year,
                date=published.date().isoformat(),
                person_id="humanity-archive",
                person_name="Humanity Archive",
                title=title,
                achievement=title,
                summary=description or f"Reported by {feed_title}.",
                impact="A reported human achievement collected from a configured public feed.",
                location=Location(
                    label=feed_title[:120],
                    realm="Earth",
                    body="Earth",
                    coordinates="Not specified by source",
                    map_x=50,
                    map_y=50,
                ),
                category="Human achievement",
                tags=tags[:12],
                source=source_url,
                created_at=datetime.now(timezone.utc).isoformat(),
            )
        )
    if len(entries) > MAX_ENTRIES_PER_FEED:
        skipped += len(entries) - MAX_ENTRIES_PER_FEED
    return events, skipped


class EventScrapingService:
    def __init__(self, events: EventService) -> None:
        self.events = events
        self.feed_urls = [
            url.strip()
            for url in os.getenv("EVENT_FEED_URLS", "").split(",")
            if url.strip()
        ][:MAX_FEEDS]
        try:
            timeout = float(os.getenv("EVENT_FEED_TIMEOUT_SECONDS", "8"))
        except ValueError:
            timeout = 8.0
        self.timeout = max(1.0, min(30.0, timeout))

    async def scrape(self) -> ScrapeResult:
        if not self.feed_urls:
            raise NoEventFeedsConfigured("Set EVENT_FEED_URLS to one or more trusted HTTPS RSS or Atom feeds.")

        fetched = await asyncio.gather(
            *(asyncio.to_thread(_fetch_feed, url, self.timeout) for url in self.feed_urls),
            return_exceptions=True,
        )
        feeds_scanned = 0
        events_added = 0
        duplicates = 0
        entries_skipped = 0
        errors: list[str] = []
        for url, result in zip(self.feed_urls, fetched):
            if isinstance(result, BaseException):
                host = urlsplit(url).hostname or "configured feed"
                errors.append(f"{host}: {type(result).__name__}")
                continue
            try:
                events, skipped = _events_from_feed(url, result)
            except (ET.ParseError, ValueError, UnicodeError) as exc:
                host = urlsplit(url).hostname or "configured feed"
                errors.append(f"{host}: {type(exc).__name__}")
                continue
            feeds_scanned += 1
            entries_skipped += skipped
            for event in events:
                if await self.events.add_external(event):
                    events_added += 1
                else:
                    duplicates += 1
        return ScrapeResult(
            feeds_configured=len(self.feed_urls),
            feeds_scanned=feeds_scanned,
            events_added=events_added,
            duplicates=duplicates,
            entries_skipped=entries_skipped,
            errors=errors,
        )
