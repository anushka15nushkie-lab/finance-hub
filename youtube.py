"""Latest uploads from YouTube channels, via YouTube's free per-channel RSS feed (no API key)."""
import calendar
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import feedparser
import requests

from news import HEADERS, IST

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
_ID = re.compile(r"(UC[\w-]{22})")
_ID_PATTERNS = [
    re.compile(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"'),
    re.compile(r'"externalId":"(UC[\w-]{22})"'),
    re.compile(r'itemprop="identifier" content="(UC[\w-]{22})"'),
    re.compile(r'"channelId":"(UC[\w-]{22})"'),
]


def handle_of(ref: str) -> str:
    """'@x', 'x', 'youtube.com/@x/videos' -> 'x'."""
    ref = ref.strip()
    m = re.search(r"youtube\.com/@([\w.\-]+)", ref)
    if m:
        return m.group(1)
    return ref.lstrip("@").split("/")[0]


def resolve(ref: str, timeout: int = 12) -> tuple[str, str]:
    """Turn a channel ID, channel URL or @handle into a channel ID. Returns (id, error)."""
    m = _ID.search(ref or "")
    if m:
        return m.group(1), ""
    handle = handle_of(ref or "")
    if not handle:
        return "", "empty channel"
    try:
        r = requests.get(f"https://www.youtube.com/@{handle}",
                         headers={**HEADERS, "Accept": "text/html", "Accept-Language": "en-US,en"},
                         cookies={"CONSENT": "YES+cb", "SOCS": "CAI"}, timeout=timeout)
        if r.status_code == 404:
            return "", f"@{handle} not found on YouTube"
        r.raise_for_status()
        for pat in _ID_PATTERNS:
            m = pat.search(r.text)
            if m:
                return m.group(1), ""
        return "", f"couldn't read the channel ID for @{handle}; paste the channel URL instead"
    except Exception as exc:
        return "", f"{type(exc).__name__}: {str(exc)[:100]}"


def fetch_channel(ch: dict, timeout: int = 12) -> tuple[list[dict], dict]:
    """ch needs 'id' (channel ID) and 'name'. Returns (videos, health). Never raises."""
    health = {"name": f"YouTube: {ch['name'] or ch.get('ref', '')}", "url": FEED.format(ch.get("id", "")),
              "ok": False, "items": 0, "error": ch.get("error", "")}
    if not ch.get("id"):
        return [], health
    try:
        r = requests.get(FEED.format(ch["id"]), headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        parsed = feedparser.parse(r.content)
        title = parsed.feed.get("title") or ch["name"] or ch.get("ref", "")
        health["name"] = f"YouTube: {ch['name'] or title}"
        videos = []
        for e in parsed.entries:
            vid = e.get("yt_videoid") or e.get("link", "").rsplit("=", 1)[-1]
            t = e.get("published_parsed")
            thumbs = e.get("media_thumbnail") or []
            stats = e.get("media_statistics") or {}
            link = e.get("link", f"https://www.youtube.com/watch?v={vid}")
            videos.append({
                "id": vid,
                "title": e.get("title", ""),
                "link": link,
                "watch": f"https://www.youtube.com/watch?v={vid}",
                "thumb": thumbs[0]["url"] if thumbs else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                "channel": ch["name"] or title,
                "channel_title": title,
                "short": "/shorts/" in link,
                "views": int(stats.get("views", 0) or 0),
                "published": (datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc).astimezone(IST)
                              if t else None),
            })
        health.update(ok=True, items=len(videos), error="")
        return videos, health
    except Exception as exc:
        health["error"] = f"{type(exc).__name__}: {str(exc)[:120]}"
        return [], health


PLAYLIST_FEED = "https://www.youtube.com/feeds/videos.xml?playlist_id={}"
_PL = re.compile(r"(?:list=)?((?:PL|UU|OL|FL)[\w-]{10,})")


def playlist_id(ref: str) -> str:
    """'https://www.youtube.com/playlist?list=PLxxx' or 'PLxxx' -> 'PLxxx' ('' if none)."""
    m = _PL.search(ref or "")
    return m.group(1) if m else ""


def fetch_playlist(pl: dict, timeout: int = 12) -> tuple[dict, dict]:
    """pl needs 'id' and optional 'name'. Returns ({'title','id','videos'}, health). Never raises.
    YouTube's playlist feed gives the first 15 videos in playlist order."""
    health = {"name": f"Playlist: {pl.get('name') or pl['id']}", "url": PLAYLIST_FEED.format(pl["id"]),
              "ok": False, "items": 0, "error": ""}
    out = {"id": pl["id"], "title": pl.get("name") or pl["id"], "about": pl.get("about", ""), "videos": []}
    try:
        r = requests.get(PLAYLIST_FEED.format(pl["id"]), headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        parsed = feedparser.parse(r.content)
        out["title"] = pl.get("name") or parsed.feed.get("title") or pl["id"]
        for e in parsed.entries:
            vid = e.get("yt_videoid") or e.get("link", "").rsplit("=", 1)[-1]
            thumbs = e.get("media_thumbnail") or []
            out["videos"].append({
                "id": vid, "title": e.get("title", ""),
                "link": f"https://www.youtube.com/watch?v={vid}&list={pl['id']}",
                "watch": f"https://www.youtube.com/watch?v={vid}",
                "thumb": thumbs[0]["url"] if thumbs else f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                "channel": e.get("author", ""), "short": False, "views": 0, "published": None,
            })
        health.update(ok=True, items=len(out["videos"]), name=f"Playlist: {out['title']}")
    except Exception as exc:
        health["error"] = f"{type(exc).__name__}: {str(exc)[:120]}"
    return out, health


def fetch_playlists(pls: list[dict]) -> tuple[list[dict], list[dict]]:
    if not pls:
        return [], []
    with ThreadPoolExecutor(max_workers=min(8, len(pls))) as pool:
        results = list(pool.map(fetch_playlist, pls))
    return [p for p, _ in results], [h for _, h in results]


def fetch_all(channels: list[dict]) -> tuple[list[dict], list[dict]]:
    if not channels:
        return [], []
    with ThreadPoolExecutor(max_workers=min(8, len(channels))) as pool:
        results = list(pool.map(fetch_channel, channels))
    epoch = datetime(1970, 1, 1, tzinfo=IST)
    videos = sorted((v for vs, _ in results for v in vs),
                    key=lambda v: v["published"] or epoch, reverse=True)
    return videos, [h for _, h in results]


def views_label(n: int) -> str:
    if not n:
        return ""
    for div, suf in ((1e7, " Cr"), (1e5, " L"), (1e3, "K")):
        if n >= div:
            return f"{n / div:.1f}".rstrip("0").rstrip(".") + suf + " views"
    return f"{n} views"
