"""Mana Isan'andro scraper with SSRF allow-list and SHA-256 duplicate-verse guard."""
from __future__ import annotations

import hashlib
import json
import logging
import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from django.conf import settings
from django.db import IntegrityError
from django.utils import timezone

from core.models import DailyMana

logger = logging.getLogger(__name__)

MAX_RESPONSE_BYTES = 1_500_000  # 1.5 MB cap against memory DoS
REQUEST_TIMEOUT_SECONDS = 15.0

VERSE_REF_RE = re.compile(
    r"\b([1-3]?\s?[A-Z][a-zàâéèêîôùç'’\-]+(?:\s+[A-Z][a-zàâéèêîôùç'’\-]+)?\s+\d{1,3}\s*[:.]\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?)"
)
QUOTED_VERSE_RE = re.compile(r"[“\"«]([^”\"»]{20,260})[”\"»]")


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
        {"apimana.mana-isanandro.fr", "www.mana-isanandro.fr", "mana-isanandro.fr"},
    )
    if parsed.scheme != "https":
        raise ValueError("Scraper source URL must use HTTPS.")
    if not parsed.hostname or parsed.hostname.lower() not in allowed_hosts:
        raise ValueError("Scraper source host is not in the allow-list.")
    return url


def _fetch_bible_passage_excerpt(reference: str) -> str:
    """Fetch Baiboly 1865 verses for the reading reference from apimana (best-effort)."""
    clean_query = re.sub(r"\s*·\s*F\.\s*\d+.*$", "", reference).strip()
    clean_query = re.sub(r"\s+F\.\s*\d+.*$", "", clean_query).strip()
    if not clean_query:
        return ""

    passage_url = validate_source_url("https://apimana.mana-isanandro.fr/api/bible-passage")
    try:
        with httpx.Client(timeout=8.0, follow_redirects=False) as client:
            resp = client.get(
                passage_url,
                params={"q": clean_query},
                headers={"Accept": "application/json"},
            )
            if resp.status_code != 200 or len(resp.content) > MAX_RESPONSE_BYTES:
                return ""
            data = resp.json()
            verses = data.get("verses") or []
            picked: list[str] = []
            total_len = 0
            for v in verses[:3]:
                txt = normalize_whitespace(str(v.get("text", "")))
                if not txt:
                    continue
                if total_len + len(txt) > 320 and picked:
                    break
                picked.append(txt)
                total_len += len(txt)
            return " ".join(picked).strip()
    except Exception:
        logger.debug("Optional bible-passage lookup failed for %s", clean_query)
        return ""


def parse_mana_api_json(
    payload: dict,
    source_url: str,
    verse_excerpt: str = "",
) -> ScrapedMana:
    """Parse JSON from https://apimana.mana-isanandro.fr/api/daily-mana-html."""
    title_html = str(payload.get("title", "") or "")
    content_html = str(payload.get("content", "") or "")
    if not title_html or not content_html:
        raise ValueError("Mana API response is missing title or content.")

    title_soup = BeautifulSoup(title_html, "html.parser")
    date_el = title_soup.find("h2")
    date_label = normalize_whitespace(date_el.get_text(" ")) if date_el else ""
    h3_tags = title_soup.find_all("h3")
    raw_ref = normalize_whitespace(h3_tags[0].get_text(" ")) if len(h3_tags) >= 1 else ""
    theme_title = normalize_whitespace(h3_tags[1].get_text(" ")) if len(h3_tags) >= 2 else ""

    reference = re.sub(r"\s+(F\.\s*\d+)\b", r" · \1", raw_ref).strip()
    if not reference:
        reference = date_label or "Mana Isan'andro"

    content_soup = BeautifulSoup(content_html, "html.parser")
    for tag in content_soup(["script", "style", "noscript"]):
        tag.decompose()

    paragraphs = [
        normalize_whitespace(p.get_text(" "))
        for p in content_soup.find_all("p")
        if normalize_whitespace(p.get_text(" "))
    ]
    if not paragraphs:
        fallback_txt = normalize_whitespace(content_soup.get_text(" "))
        if fallback_txt:
            paragraphs = [fallback_txt]

    if not paragraphs:
        raise ValueError("Mana API response contains no explanation paragraphs.")

    body = "\n\n".join(paragraphs)
    mana_explanation = f"{theme_title}\n\n{body}" if theme_title else body

    if verse_excerpt:
        verse_text = verse_excerpt
    else:
        quote_match = QUOTED_VERSE_RE.search(body)
        if theme_title and quote_match:
            verse_text = f"{theme_title} — “{normalize_whitespace(quote_match.group(1))}”"
        elif theme_title and date_label:
            first_sentence = paragraphs[0].split(".")[0].strip()
            verse_text = f"{theme_title} ({date_label}) — {first_sentence}."
        elif quote_match:
            verse_text = f"“{normalize_whitespace(quote_match.group(1))}”"
        else:
            verse_text = paragraphs[0]

    return ScrapedMana(
        reference=reference[:120],
        verse_text=verse_text,
        mana_explanation=mana_explanation,
        source_url=source_url,
    )


def _parse_mana_api_container(soup: BeautifulSoup, source_url: str) -> ScrapedMana | None:
    """Parse legacy WordPress _manaapi_ / _manaapifin_ HTML blocks if encountered."""
    target_div = None
    for selector in ("div.et_pb_text_inner", "div.entry-content", "article"):
        candidates = [
            el
            for el in soup.select(selector)
            if "_manaapi_" in el.get_text(" ") and "_manaapifin_" in el.get_text(" ")
        ]
        if candidates:
            target_div = min(candidates, key=lambda el: len(el.get_text(" ")))
            break

    if target_div is None:
        return None

    date_heading = target_div.find("h2")
    date_label = normalize_whitespace(date_heading.get_text(" ")) if date_heading else ""

    h3_tags = target_div.find_all("h3")
    raw_ref = normalize_whitespace(h3_tags[0].get_text(" ")) if len(h3_tags) >= 1 else ""
    theme_title = normalize_whitespace(h3_tags[1].get_text(" ")) if len(h3_tags) >= 2 else ""

    reference = re.sub(r"\s+(F\.\s*\d+)\b", r" · \1", raw_ref).strip()

    paragraphs: list[str] = []
    started = False
    for el in target_div.find_all(["span", "p"]):
        raw_txt = normalize_whitespace(el.get_text(" "))
        if "_manaapi_" in raw_txt:
            started = True
            if el.name == "span":
                continue
        if "_manaapifin_" in raw_txt or "_vakitenyapi_" in raw_txt:
            break
        if el.name != "p":
            continue
        if not started and paragraphs:
            continue
        cleaned = raw_txt.replace("_manaapi_", "").replace("_manaapifin_", "").strip()
        if cleaned:
            paragraphs.append(cleaned)

    if not reference or not paragraphs:
        return None

    mana_explanation = "\n\n".join(paragraphs)
    quote_match = QUOTED_VERSE_RE.search(mana_explanation)
    if theme_title and quote_match:
        verse_text = f"{theme_title} — “{normalize_whitespace(quote_match.group(1))}”"
    elif theme_title and date_label:
        first_sentence = paragraphs[0].split(".")[0].strip()
        verse_text = f"{theme_title} ({date_label}) — {first_sentence}."
    elif quote_match:
        verse_text = f"“{normalize_whitespace(quote_match.group(1))}”"
    else:
        verse_text = paragraphs[0]

    return ScrapedMana(
        reference=reference[:120],
        verse_text=verse_text,
        mana_explanation=mana_explanation,
        source_url=source_url,
    )


def parse_mana_html(html: str, source_url: str) -> ScrapedMana:
    """Extract scripture reference, verse text, and devotional explanation from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
        tag.decompose()

    # 1. Legacy Mana Isan'andro (_manaapi_ ... _manaapifin_) block
    live_parsed = _parse_mana_api_container(soup, source_url)
    if live_parsed is not None:
        return live_parsed

    # 2. Explicit semantic selectors fallback (structured templates & unit tests)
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


def fetch_mana_html(url: str, target_date: date | None = None) -> str:
    """Fetch JSON or HTML securely with strict timeout, TLS verification, and size limit."""
    safe_url = validate_source_url(url)
    headers = {
        "User-Agent": "MofonAinaDevotionalBot/1.0 (+https://mofon-aina.app)",
        "Accept": "application/json, text/html, application/xhtml+xml;q=0.9",
    }
    params = {"dt": target_date.isoformat()} if target_date and "apimana." in safe_url else None
    with httpx.Client(
        timeout=REQUEST_TIMEOUT_SECONDS,
        follow_redirects=True,
        max_redirects=3,
    ) as client:
        response = client.get(safe_url, params=params, headers=headers)
        response.raise_for_status()
        validate_source_url(str(response.url))
        if len(response.content) > MAX_RESPONSE_BYTES:
            raise ValueError("Remote response exceeds maximum allowed size.")
        return response.text


def fetch_and_ingest_mana(
    source_url: str | None = None,
    target_date: date | None = None,
    html_override: str | None = None,
    force: bool = False,
) -> IngestResult:
    """Run Mana Isan'andro ingestion with SHA-256 anti-duplicate verification."""
    mana_date = target_date or timezone.localdate()
    url = validate_source_url(source_url or settings.MANA_SOURCE_URL)
    raw_body = (
        html_override
        if html_override is not None
        else fetch_mana_html(url, target_date=mana_date)
    )

    scraped: ScrapedMana | None = None
    stripped = raw_body.lstrip()
    if stripped.startswith("{"):
        payload = json.loads(raw_body)
        # First parse without extra network call to inspect reference
        prelim = parse_mana_api_json(payload, source_url=url)
        excerpt = _fetch_bible_passage_excerpt(prelim.reference) if html_override is None else ""
        scraped = (
            parse_mana_api_json(payload, source_url=url, verse_excerpt=excerpt)
            if excerpt
            else prelim
        )
    else:
        scraped = parse_mana_html(raw_body, source_url=url)

    new_hash = compute_content_hash(scraped.reference, scraped.verse_text)

    if not force and DailyMana.objects.filter(content_hash=new_hash).exists():
        logger.info("Mana source content unchanged; scheduling retry.")
        return IngestResult(created=False, status="stale_content_retrying", mana=None)

    try:
        mana, created = DailyMana.objects.update_or_create(
            date=mana_date,
            defaults={
                "reference": scraped.reference,
                "verse_text": scraped.verse_text,
                "mana_explanation": scraped.mana_explanation,
                "adapted_explanations": {},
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
