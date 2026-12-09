"""Fetch RSS/Atom feeds, clean them up, sort headlines into categories, merge duplicates."""
import calendar
import html
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

import feedparser
import requests

from sources import CATEGORIES, OTHER

IST = timezone(timedelta(hours=5, minutes=30))
HEADERS = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
           "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"}
MAX_PER_FEED = 40

# ------------------------------------------------------------------ fetching

def fetch_feed(feed: dict, timeout: int = 12) -> tuple[list[dict], dict]:
    """Download one feed. Returns (items, health). Never raises."""
    health = {"name": feed["name"], "url": feed["url"], "ok": False, "items": 0, "error": ""}
    try:
        r = requests.get(feed["url"], headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        parsed = feedparser.parse(r.content)
        if parsed.bozo and not parsed.entries:
            raise ValueError("not a valid RSS/Atom feed")
        items = [_clean(e, feed) for e in parsed.entries[:MAX_PER_FEED]]
        items = [i for i in items if i["title"] and i["link"]]
        health.update(ok=True, items=len(items))
        return items, health
    except Exception as exc:  # network errors, 403s, bad XML...
        health["error"] = f"{type(exc).__name__}: {str(exc)[:120]}"
        return [], health


def fetch_many(feeds: list[dict], workers: int = 12) -> tuple[list[dict], list[dict]]:
    """Fetch feeds in parallel. Returns (all items, health per feed)."""
    if not feeds:
        return [], []
    with ThreadPoolExecutor(max_workers=min(workers, len(feeds))) as pool:
        results = list(pool.map(fetch_feed, feeds))
    items = [i for its, _ in results for i in its]
    return items, [h for _, h in results]


# ------------------------------------------------------------------ cleaning
_TAGS = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def strip_html(text: str) -> str:
    return _WS.sub(" ", html.unescape(_TAGS.sub(" ", text or ""))).strip()


def _when(entry) -> datetime | None:
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    if not t:
        return None
    return datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc).astimezone(IST)


_IMG = re.compile(r"""<img[^>]+src=["']([^"']+)["']""", re.I)


def _image(entry) -> str:
    """Best-effort picture for a story: media tags, enclosures, or the first <img> in the summary."""
    for key in ("media_content", "media_thumbnail"):
        for m in entry.get(key) or []:
            url = m.get("url", "")
            if url and (m.get("medium") in (None, "image") or "image" in m.get("type", "image")):
                return url
    for l in entry.get("links") or []:
        if l.get("rel") == "enclosure" and l.get("type", "").startswith("image") and l.get("href"):
            return l["href"]
    for field in ("summary", "content"):
        raw = entry.get(field, "")
        if isinstance(raw, list):
            raw = " ".join(c.get("value", "") for c in raw)
        m = _IMG.search(raw or "")
        if m:
            return m.group(1)
    return ""


def _clean(entry, feed: dict) -> dict:
    title = strip_html(entry.get("title", ""))
    source = feed["name"]
    image = _image(entry)
    image = image if image.startswith("http") else ""
    summary = strip_html(entry.get("summary", ""))
    if "news.google.com" in feed["url"]:
        # Google News titles look like "Headline - Outlet"; summary is just links.
        src = entry.get("source", {})
        outlet = src.get("title") if hasattr(src, "get") else None
        if " - " in title:
            title, tail = title.rsplit(" - ", 1)
            outlet = outlet or tail
        source = outlet or "Google News"
        summary = ""
    if len(summary) > 280:
        summary = summary[:277].rsplit(" ", 1)[0] + "…"
    if summary.lower().startswith(title.lower()[:40]) and len(summary) < len(title) + 20:
        summary = ""  # summary that just repeats the headline
    return {
        "title": title,
        "link": entry.get("link", ""),
        "summary": summary,
        "source": source,
        "feed": feed["name"],
        "hint": feed.get("hint"),
        "region": feed.get("region", ""),
        "image": image if "news.google.com" not in feed["url"] else "",
        "published": _when(entry),
    }


# ------------------------------------------------------------------ categorising

def _pattern(words: list[str]) -> re.Pattern:
    alts = "|".join(re.escape(w) for w in sorted(set(words), key=len, reverse=True))
    return re.compile(rf"(?<![a-z0-9])(?:{alts})(?![a-z0-9])")


_PATTERNS = {cat: _pattern(words) for cat, words in CATEGORIES.items()}


def classify(title: str, summary: str = "", hint: str | None = None) -> tuple[str, dict]:
    """Return (best category, scores). 3 pts per keyword in title, 1 in summary, +2 for feed hint."""
    t, s = title.lower(), summary.lower()
    scores = {}
    for cat, pat in _PATTERNS.items():
        score = 3 * len(set(pat.findall(t))) + len(set(pat.findall(s)))
        if score and cat == hint:
            score += 2
        if score:
            scores[cat] = score
    if not scores:
        return (hint if hint in CATEGORIES else OTHER), scores
    order = list(CATEGORIES)
    best = max(scores, key=lambda c: (scores[c], -order.index(c)))
    return best, scores


# ------------------------------------------------------------------ merging duplicates
_STOP = set("""a an the and or of to in on for with at by from as is are was were be been it its
this that after over amid into up down new says say said may could will would vs via than more
most how why what when who top live today week year""".split())


def _tokens(title: str) -> frozenset:
    return frozenset(w for w in re.findall(r"[a-z0-9&]+", title.lower())
                     if len(w) > 2 and w not in _STOP)


def build_stories(items: list[dict], threshold: float = 0.5) -> list[dict]:
    """Group near-identical headlines into one story; count how many outlets ran it."""
    epoch = datetime(1970, 1, 1, tzinfo=IST)
    items = sorted(items, key=lambda i: i["published"] or epoch, reverse=True)
    stories: list[dict] = []
    for it in items:
        toks = _tokens(it["title"])
        if not toks:
            continue
        match = None
        for st in stories:
            inter = len(toks & st["_toks"])
            if inter and inter / len(toks | st["_toks"]) >= threshold:
                match = st
                break
        if match:
            match["sources"].add(it["source"])
            if not match["summary"] and it["summary"]:
                match["summary"] = it["summary"]
            if not match.get("image") and it.get("image"):
                match["image"] = it["image"]
            match["hints"].add(it["hint"])
            continue
        stories.append({**it, "_toks": toks, "sources": {it["source"]}, "hints": {it["hint"]}})
    for st in stories:
        hint = st["hint"] or next((h for h in st["hints"] if h), None)
        st["category"], st["scores"] = classify(st["title"], st["summary"], hint)
        st["coverage"] = len(st["sources"])
        st["also"] = sorted(st["sources"] - {st["source"]})
        del st["_toks"], st["hints"]
    return stories


def ago(dt: datetime | None, now: datetime | None = None) -> str:
    if not dt:
        return ""
    secs = int(((now or datetime.now(IST)) - dt).total_seconds())
    if secs < 60:
        return "just now"
    if secs < 3600:
        return f"{secs // 60}m ago"
    if secs < 86400:
        return f"{secs // 3600}h ago"
    return dt.strftime("%d %b")
