"""Mana Isan'andro scraper with SSRF allow-list and SHA-256 duplicate-verse guard."""
from __future__ import annotations

import hashlib
import logging
import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from django.conf import settings
from django.db import IntegrityError

from core.models import DailyMana

logger = logging.getLogger(__name__)

MAX_RESPONSE_BYTES = 1_500_000  # 1.5 MB cap against memory DoS
REQUEST_TIMEOUT_SECONDS = 15.0

VERSE_REF_RE = re.compile(
    r"\b([1-3]?\s?[A-Z][a-zàâéèêîôùç'’\-]+(?:\s+[A-Z][a-zàâéèêîôùç'’\-]+)?\s+\d{1,3}\s*:\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?)"
)


@dataclass(frozen=True)
class ScrapedMana:
    reference: str
    verse_text: str
    mana_explanation: str
    source_url: str


@dataclass(frozen=True)
class IngestResult:
    created: bool
    status: str
    mana: DailyMana | None = None


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def compute_content_hash(reference: str, verse_text: str) -> str:
    """Compute SHA-256 anti-duplicate hash matching the blueprint specification."""
    normalized = f"{reference.strip().lower()}::{verse_text.strip()[:250].lower()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def validate_source_url(url: str) -> str:
    """Restrict outbound fetches to HTTPS on allow-listed Mana Isan'andro hosts."""
    parsed = urlparse(url)
    allowed_hosts = getattr(
        settings,
        "MANA_ALLOWED_HOSTS",
        {"www.mana-isanandro.fr", "mana-isanandro.fr"},
    )
    if parsed.scheme != "https":
        raise ValueError("Scraper source URL must use HTTPS.")
    if not parsed.hostname or parsed.hostname.lower() not in allowed_hosts:
        raise ValueError("Scraper source host is not in the allow-list.")
    return url


def parse_mana_html(html: str, source_url: str) -> ScrapedMana:
    """Extract scripture reference, verse text, and devotional explanation from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        tag.decompose()

    # 1. Explicit semantic selectors first (supports custom/structured Mana templates)
    ref_el = soup.select_one(
        ".mana-reference, .verse-reference, [data-mana='reference'], h2.reference, .entry-title"
    )
    verse_el = soup.select_one(
        ".mana-verse, .verse-text, [data-mana='verse'], blockquote"
    )
    body_container = soup.select_one(
        ".mana-explanation, .mana-content, [data-mana='explanation'], article, .entry-content, main"
    ) or soup.body

    reference = normalize_whitespace(ref_el.get_text(" ")) if ref_el else ""
    verse_text = normalize_whitespace(verse_el.get_text(" ")) if verse_el else ""

    paragraphs: list[str] = []
    if body_container:
        for p in body_container.find_all("p"):
            text = normalize_whitespace(p.get_text(" "))
            if not text or len(text) < 8:
                continue
            if verse_text and text == verse_text:
                continue
            if reference and text == reference:
                continue
            paragraphs.append(text)

    # 2. Heuristic fallback for unstructured Mana Isan'andro articles
    if not reference:
        full_text = normalize_whitespace(
            body_container.get_text(" ") if body_container else soup.get_text(" ")
        )
        match = VERSE_REF_RE.search(full_text)
        if match:
            reference = normalize_whitespace(match.group(1))

    if not verse_text and paragraphs:
        verse_text = paragraphs.pop(0)

    mana_explanation = "\n\n".join(paragraphs).strip()
    if not reference or not verse_text or not mana_explanation:
        raise ValueError(
            "Unable to extract complete Mana devotional (reference, verse, explanation)."
        )

    return ScrapedMana(
        reference=reference[:120],
        verse_text=verse_text,
        mana_explanation=mana_explanation,
        source_url=source_url,
    )


def fetch_mana_html(url: str) -> str:
    """Fetch HTML securely with strict timeout, TLS verification, and size limit."""
    safe_url = validate_source_url(url)
    headers = {
        "User-Agent": "MofonAinaDevotionalBot/1.0 (+https://mofon-aina.app)",
        "Accept": "text/html,application/xhtml+xml;q=0.9",
    }
    with httpx.Client(
        timeout=REQUEST_TIMEOUT_SECONDS,
        follow_redirects=True,
        max_redirects=3,
    ) as client:
        response = client.get(safe_url, headers=headers)
        response.raise_for_status()
        # Re-validate final URL after any redirects against allow-list
        validate_source_url(str(response.url))
        if len(response.content) > MAX_RESPONSE_BYTES:
            raise ValueError("Remote response exceeds maximum allowed size.")
        return response.text


def fetch_and_ingest_mana(
    source_url: str | None = None,
    target_date: date | None = None,
    html_override: str | None = None,
) -> IngestResult:
    """Run Mana Isan'andro ingestion with SHA-256 anti-duplicate verification."""
    url = validate_source_url(source_url or settings.MANA_SOURCE_URL)
    html = html_override if html_override is not None else fetch_mana_html(url)
    scraped = parse_mana_html(html, source_url=url)
    new_hash = compute_content_hash(scraped.reference, scraped.verse_text)

    if DailyMana.objects.filter(content_hash=new_hash).exists():
        logger.info("Mana source content unchanged; scheduling retry.")
        return IngestResult(created=False, status="stale_content_retrying", mana=None)

    mana_date = target_date or date.today()
    try:
        mana, created = DailyMana.objects.update_or_create(
            date=mana_date,
            defaults={
                "reference": scraped.reference,
                "verse_text": scraped.verse_text,
                "mana_explanation": scraped.mana_explanation,
                "source_url": scraped.source_url,
                "content_hash": new_hash,
            },
        )
    except IntegrityError:
        return IngestResult(created=False, status="stale_content_retrying", mana=None)

    return IngestResult(
        created=True,
        status="created" if created else "updated",
        mana=mana,
    )
