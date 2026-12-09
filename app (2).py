"""Finance Hub: your daily overview of markets, news, newsletters and finance videos.
Run with:  python -m streamlit run app.py
Pages (sidebar): Overview → Markets → News → Newsletters → YouTube
"""
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Finance Hub", page_icon="📈", layout="wide")

import markets  # noqa: E402
import news  # noqa: E402
import youtube  # noqa: E402
from concepts import CONCEPTS  # noqa: E402
from sources import (CATEGORIES, DEFAULT_WATCHLIST, EVENTS, MARKET_GROUPS,  # noqa: E402
                     NEWS_FEEDS, NIFTY50, OTHER, READ_FEEDS, SECTORS, USER_NAME,
                     YT_CHANNELS, YT_PLAYLISTS)

IST = news.IST
st.markdown("""<style>
.block-container{padding-top:2.4rem;padding-bottom:3rem;max-width:1400px}
section[data-testid="stSidebar"][data-collapsed="false"]{max-width:250px!important;min-width:180px!important}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]{padding-top:.2rem;padding-bottom:.2rem}
[data-testid="stMetricValue"]{font-size:1.5rem}
.heat{display:grid;grid-template-columns:repeat(auto-fill,minmax(100px,1fr));gap:6px;margin:.25rem 0 .5rem}
.heat div{border-radius:8px;padding:9px 10px;font-size:13px;line-height:1.35}
.heat b{display:block;font-size:15px;font-weight:600}
.mv{display:grid;grid-template-columns:minmax(0,1fr) auto auto;column-gap:12px;font-size:14px;
  font-variant-numeric:tabular-nums;margin-bottom:.5rem}
.mv .h{grid-column:1/-1;font-weight:600;padding:0 0 6px;border-bottom:1px solid rgba(128,128,128,.3)}
.mv span{padding:6px 0;border-bottom:1px solid rgba(128,128,128,.12);white-space:nowrap}
.mv .n{overflow:hidden;text-overflow:ellipsis}
.mv .p{text-align:right;opacity:.8}
.mv .c{text-align:right;font-weight:600}
.up{color:#16a34a}.dn{color:#dc2626}
.tile{border:1px solid rgba(128,128,128,.28);border-radius:10px;padding:10px 12px 0;overflow:hidden}
.tile .l{font-size:13px;opacity:.72;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile .v{font-size:21px;font-weight:600;line-height:1.3;font-variant-numeric:tabular-nums;white-space:nowrap}
.tile .d{font-size:13px;font-variant-numeric:tabular-nums;white-space:nowrap}
.tile svg{display:block;width:calc(100% + 24px);height:34px;margin:6px -12px 0}
div[data-testid="stColumn"] .stButton{margin-top:-10px}
.tile{background:light-dark(#ffffff,#162032)}
[class*="st-key-card_"]{background:light-dark(#ffffff,#162032);border:1px solid light-dark(#e3e8f0,#243049);
  border-radius:14px;padding:16px 18px 12px;box-shadow:0 1px 2px rgba(16,24,40,.05)}
.hello{font-size:30px;font-weight:700;line-height:1.15;letter-spacing:-.01em}
.sub{opacity:.75;font-size:16px;margin-top:4px}
.ch{display:flex;align-items:center;gap:10px;font-size:18px;font-weight:700;line-height:1.2;white-space:nowrap}
.ch svg{color:light-dark(#1e3a6e,#8fb0ec);flex:none}
.rs{text-align:right;font-size:13px;opacity:.8}
.glob{font-size:13.5px;line-height:1.6}.glob>span{font-weight:700;margin-right:8px}
.st,.nl{display:flex;gap:12px;align-items:center;padding:9px 0;border-top:1px solid light-dark(#eef1f6,#223047);
  text-decoration:none!important;color:inherit!important}
.st:first-child,.nl:first-child,.ev:first-child{border-top:0}
.st img,.st .ph{width:96px;height:60px;border-radius:8px;object-fit:cover;flex:none}
.st .ph{display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:20px}
.st b{display:block;font-size:15px;line-height:1.3;font-weight:600}
.st small,.ev small,.nl small{display:block;opacity:.65;font-size:12.5px;margin-top:3px}
.st:hover b,.nl:hover div,.vd:hover span{text-decoration:underline}
.ev{display:flex;gap:10px;align-items:center;padding:8px 0;border-top:1px solid light-dark(#eef1f6,#223047)}
.ev .dt{flex:none;width:58px;text-align:center;background:light-dark(#eef2f8,#1e2a40);border-radius:8px;
  padding:8px 0;font-weight:700;font-size:14px}
.ev .cc{flex:none;font-size:10.5px;font-weight:700;padding:2px 5px;border-radius:4px;color:#fff;background:#64748b}
.cc-IN{background:#ea7a1c!important}.cc-US{background:#1d4ed8!important}
.ev b{display:block;font-size:14px;font-weight:600;line-height:1.3}
.cc-box{background:light-dark(#f4f7fc,#1b263a);border-radius:12px;padding:14px 16px;margin-bottom:.5rem}
.cc-box .tag{font-size:12px;font-weight:700;color:light-dark(#1e3a6e,#8fb0ec)}
.cc-box h4{margin:.15rem 0 .45rem;font-size:19px;padding:0;line-height:1.25}
.cc-box p{font-size:14px;margin:0 0 .5rem;line-height:1.5}
.nl .av{flex:none;width:38px;height:38px;border-radius:9px;color:#fff;font-weight:700;display:flex;
  align-items:center;justify-content:center;font-size:17px}
.nl div{font-size:14.5px;line-height:1.35}
.vgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.vd{text-decoration:none!important;color:inherit!important;display:block}
.vd img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:10px;background:light-dark(#e5e9f0,#1e2a40);
  display:block;margin-bottom:6px}
.vd b{display:block;font-size:13.5px}
.vd span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:13.5px;opacity:.85}
.vd small{opacity:.6;font-size:12px}
.muted{opacity:.6}
[class*="st-key-card_"] [data-testid="stPageLink"] [data-testid="stIconMaterial"]{display:none}
[class*="st-key-card_"] [data-testid="stPageLink"] a{padding:2px 4px;white-space:nowrap}
[class*="st-key-card_"] [data-testid="stPageLink"] p{font-size:14px;font-weight:600;color:light-dark(#1e3a6e,#8fb0ec)}
.list{display:block}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> [class*="st-key-card_"]){flex:1 1 auto}
[data-testid="stLayoutWrapper"] > [class*="st-key-card_"]{height:100%}
.ch span{overflow:hidden;text-overflow:ellipsis}
[class*="st-key-card_"] [data-testid="stMarkdownContainer"]:has(.ch){min-width:0;overflow:hidden}
.mv + .mv{margin-top:.9rem}
@media(max-width:700px){.vgrid{grid-template-columns:1fr 1fr}.hello{font-size:24px}.rs{text-align:left}}

</style>""", unsafe_allow_html=True)


# ============================================================ helpers
_MD = re.compile(r"([\\`*_{}\[\]()#+!|$~<>])")


def esc(text: str) -> str:
    """Escape markdown so headlines with $ or [ ] render as plain text."""
    return _MD.sub(r"\\\1", str(text or ""))


def html_esc(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


def safe_url(url: str) -> str:
    return (url or "").replace(" ", "%20").replace("(", "%28").replace(")", "%29")


def pct_md(p: float, inverse: bool = False) -> str:
    good = (p < 0) if inverse else (p >= 0)
    return f":{'green' if good else 'red'}[{p:+.2f}%]"


def feed_key(feeds):
    return tuple((f["name"], f["url"], f.get("hint"), f.get("region", "")) for f in feeds)


def from_key(key):
    return [{"name": n, "url": u, "hint": h, "region": r} for n, u, h, r in key]


def to_feed_url(url: str) -> str:
    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url
    if re.search(r"(feed|rss|atom|\.xml)/?$", url, re.I):
        return url
    return url.rstrip("/") + "/feed"


def chunks(seq, n):
    return [seq[i:i + n] for i in range(0, len(seq), n)]


# ============================================================ cached loaders
@st.cache_data(ttl=600, show_spinner="Fetching headlines…")
def load_news(key):
    items, health = news.fetch_many(from_key(key))
    return news.build_stories(items), health, datetime.now(IST)


@st.cache_data(ttl=900, show_spinner="Fetching newsletters…")
def load_reads(key):
    items, health = news.fetch_many(from_key(key))
    epoch = datetime(1970, 1, 1, tzinfo=IST)
    items.sort(key=lambda i: i["published"] or epoch, reverse=True)
    return items, health, datetime.now(IST)


@st.cache_data(ttl=7 * 86400, show_spinner=False)
def resolve_channel(ref):
    cid, err = youtube.resolve(ref)
    if not cid:
        raise LookupError(err)  # errors aren't cached, so a failed lookup retries next time
    return cid


@st.cache_data(ttl=1800, show_spinner="Fetching latest videos…")
def load_videos(key):
    chans = [{"name": n, "ref": r, "id": i, "error": e} for n, r, i, e in key]
    vids, health = youtube.fetch_all(chans)
    return vids, health, datetime.now(IST)


@st.cache_data(ttl=6 * 3600, show_spinner="Fetching playlists…")
def load_playlists(key):
    return youtube.fetch_playlists([{"name": n, "id": i, "about": a} for n, i, a in key])


def channel_key(entries):
    out = []
    for c in entries:
        try:
            cid, err = resolve_channel(c["ref"]), ""
        except LookupError as exc:
            cid, err = "", str(exc)
        out.append((c.get("name", ""), c["ref"], cid, err))
    return tuple(out)


@st.cache_data(ttl=55, show_spinner=False)
def load_snapshot(symbols):
    try:
        return markets.snapshot(list(symbols)), ""
    except Exception as exc:
        return {}, f"{type(exc).__name__}: {exc}"


@st.cache_data(ttl=240, show_spinner="Loading Nifty 50 stocks…")
def load_slow_snapshot(symbols):
    """Same as load_snapshot but cached 4 min: used for the 50-stock movers list."""
    try:
        return markets.snapshot(list(symbols)), ""
    except Exception as exc:
        return {}, f"{type(exc).__name__}: {exc}"


@st.cache_data(ttl=55, show_spinner=False)
def load_history(symbol, rng):
    try:
        return markets.history(symbol, rng), ""
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


# ============================================================ sidebar settings
with st.sidebar:
    with st.expander("Settings"):
        auto = st.toggle("Live auto-refresh", value=True,
                         help="Prices refresh on the interval below; news every 10 min.")
        every = st.select_slider("Price refresh every", options=[30, 60, 120, 300], value=60,
                                 format_func=lambda s: f"{s} s" if s < 60 else f"{s // 60} min")
        if st.button("Refresh everything now", width="stretch"):
            st.cache_data.clear()
            st.rerun()

    with st.expander("Watchlist & sources"):
        saved_watch = st.query_params.get("watch", DEFAULT_WATCHLIST)
        watch_raw = st.text_input("Watchlist (Yahoo symbols)", value=saved_watch, key="watch",
                                  help="NSE: add .NS (TCS.NS). BSE: .BO. US: plain (AAPL). "
                                       "Saved in the page link, so bookmark it.")
        if watch_raw != saved_watch:
            st.query_params["watch"] = watch_raw

        saved_nl = [s for s in st.query_params.get("nl", "").split(",") if s.strip()]
        new_src = st.text_input("Add a newsletter", placeholder="any Substack link, e.g. kyla.substack.com",
                                key="nl_new", autocomplete="off")
        if st.button("Add newsletter", width="stretch", disabled=not new_src):
            url = to_feed_url(new_src)
            if url not in saved_nl and url not in [f["url"] for f in READ_FEEDS]:
                saved_nl.append(url)
                st.query_params["nl"] = ",".join(saved_nl)
            st.toast(f"Added {url}. Bookmark the page to keep it.")
        if saved_nl:
            keep_nl = st.multiselect("Your added newsletters", saved_nl, default=saved_nl,
                                     format_func=lambda u: urlparse(u).netloc.replace("www.", ""),
                                     help="Remove one with its ×. Saved in the page link.")
            if keep_nl != saved_nl:
                saved_nl = keep_nl
                if keep_nl:
                    st.query_params["nl"] = ",".join(keep_nl)
                else:
                    del st.query_params["nl"]

        saved_yt = [s for s in st.query_params.get("yt", "").split(",") if s.strip()]
        saved_pl = [s for s in st.query_params.get("pl", "").split(",") if s.strip()]
        new_yt = st.text_input("Add a YouTube channel or playlist",
                               placeholder="@handle, channel link or playlist link", key="yt_new",
                               autocomplete="off")
        if st.button("Add to YouTube", width="stretch", disabled=not new_yt):
            ref = new_yt.strip()
            pid = youtube.playlist_id(ref) if ("list=" in ref or ref.startswith("PL")) else ""
            if pid:
                if pid not in saved_pl:
                    saved_pl.append(pid)
                    st.query_params["pl"] = ",".join(saved_pl)
                st.toast("Playlist added. Find it under YouTube → Playlists. Bookmark the page to keep it.")
            else:
                ref = ref if youtube._ID.search(ref) else "@" + youtube.handle_of(ref)
                if ref not in saved_yt:
                    saved_yt.append(ref)
                    st.query_params["yt"] = ",".join(saved_yt)
                st.toast(f"Added {ref}. Bookmark the page to keep it.")
        if saved_pl:
            keep_pl = st.multiselect("Your added playlists", saved_pl, default=saved_pl,
                                     help="Remove one with its ×. Saved in the page link.")
            if keep_pl != saved_pl:
                saved_pl = keep_pl
                if keep_pl:
                    st.query_params["pl"] = ",".join(keep_pl)
                else:
                    del st.query_params["pl"]
        if saved_yt:
            keep = st.multiselect("Your added channels", saved_yt, default=saved_yt,
                                  help="Remove one with its ×. Saved in the page link.")
            if keep != saved_yt:
                saved_yt = keep
                if keep:
                    st.query_params["yt"] = ",".join(keep)
                else:
                    del st.query_params["yt"]
    show_health = st.toggle("Show source health", value=False)

# ============================================================ shared state
now = datetime.now(IST)
watchlist = [s.strip().upper() for s in watch_raw.split(",") if s.strip()][:20]
label_of = {sym: lbl for rows in MARKET_GROUPS.values() for (lbl, sym, *_) in rows}
inverse = {sym for rows in MARKET_GROUPS.values() for (_, sym, *opt) in rows
           if opt and opt[0].get("inverse")}
all_syms = tuple(list(label_of) + [w for w in watchlist if w not in label_of])
sector_syms = tuple(s for _, s in SECTORS)
nifty_syms = tuple(f"{s}.NS" for s in NIFTY50)
read_feeds = READ_FEEDS + [{"name": urlparse(u).netloc.replace("www.", ""), "url": u,
                             "about": "Added by you", "region": "Mine"} for u in saved_nl]
yt_entries = YT_CHANNELS + [{"name": "", "ref": r} for r in saved_yt]
pl_entries = ([{"name": p["name"], "id": youtube.playlist_id(p["ref"]), "about": p.get("about", "")}
               for p in YT_PLAYLISTS]
              + [{"name": "", "id": pid, "about": "Added by you"} for pid in saved_pl])
EPOCH = datetime(1970, 1, 1, tzinfo=IST)


def get_news():
    return load_news(feed_key(NEWS_FEEDS))


def get_reads():
    return load_reads(feed_key(read_feeds))


def get_videos():
    return load_videos(channel_key(yt_entries))


def get_playlists():
    return load_playlists(tuple((p["name"], p["id"], p["about"]) for p in pl_entries if p["id"]))


def play(v):
    st.session_state["playing"] = {"url": v["watch"], "title": v["title"], "channel": v["channel"]}
    st.toast("Playing at the top of the YouTube page")


def keep_news_fresh(fetched):
    if auto:
        @st.fragment(run_every=600)
        def _tick():
            if (datetime.now(IST) - fetched).total_seconds() > 600:
                st.rerun()
        _tick()


# ============================================================ shared renderers
def render_story(it, show_summary=True):
    meta = f":gray[{esc(it['source'])} · {news.ago(it['published'], now)}]"
    if it.get("coverage", 1) > 1:
        meta += f" · :blue[{it['coverage']} outlets]"
    st.markdown(f"**[{esc(it['title'])}]({safe_url(it['link'])})**  \n{meta}")
    if show_summary and it.get("summary"):
        st.caption(esc(it["summary"]))


def heatmap(snap):
    cells = []
    for name, sym in SECTORS:
        q = snap.get(sym)
        if not q:
            continue
        p = q["pct"]
        a = min(abs(p) / 2.0, 1.0) * 0.7 + 0.12
        rgb = "22,163,74" if p >= 0 else "220,38,38"
        ink = "#fff" if a > 0.5 else "inherit"
        cells.append(f'<div style="background:rgba({rgb},{a:.2f});color:{ink}">'
                     f'{html_esc(name)}<b>{p:+.2f}%</b></div>')
    if cells:
        st.markdown(f'<div class="heat">{"".join(cells)}</div>', unsafe_allow_html=True)
    else:
        st.caption("Sector data unavailable right now.")


def movers(n=5, stacked=False):
    snap, err = load_slow_snapshot(nifty_syms)
    rows = sorted(((s.replace(".NS", ""), q) for s, q in snap.items()), key=lambda r: r[1]["pct"])
    if not rows:
        st.caption("Stock data unavailable right now." + (f" `{err}`" if err else ""))
        return
    def block(title, items):
        cells = "".join(
            f"<span class='n'>{html_esc(s)}</span><span class='p'>{markets.fmt_price(q['price'])}</span>"
            f"<span class='c {'up' if q['pct'] >= 0 else 'dn'}'>{q['pct']:+.2f}%</span>"
            for s, q in items)
        return f"<div class='mv'><span class='h'>{title}</span>{cells}</div>"

    if stacked:
        st.markdown(block("Top gainers", rows[::-1][:n]) + block("Top losers", rows[:n]),
                    unsafe_allow_html=True)
        return
    c1, c2 = st.columns(2, gap="medium")
    c1.markdown(block("Top gainers", rows[::-1][:n]), unsafe_allow_html=True)
    c2.markdown(block("Top losers", rows[:n]), unsafe_allow_html=True)


def tile(lbl, sym, q):
    """Compact price card: label, price, change, 1-month sparkline (inline SVG)."""
    if not q:
        st.markdown(f"<div class='tile'><div class='l'>{html_esc(lbl)}</div><div class='v'>—</div>"
                    f"<div class='d'>no data for {html_esc(sym)}</div><svg></svg></div>",
                    unsafe_allow_html=True)
        return
    good = (q["pct"] < 0) if sym in inverse else (q["pct"] >= 0)
    col = "#16a34a" if good else "#dc2626"
    pts = q["spark"] or [q["price"]]
    lo, hi = min(pts), max(pts)
    span = (hi - lo) or 1
    xy = [(i * 100 / max(len(pts) - 1, 1), 30 - (p - lo) / span * 26 - 2) for i, p in enumerate(pts)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in xy)
    arrow = "▲" if q["pct"] >= 0 else "▼"
    st.markdown(
        f"<div class='tile' title='{html_esc(sym)} · 1-month trend · last bar {q['asof']}'>"
        f"<div class='l'>{html_esc(lbl)}</div>"
        f"<div class='v'>{markets.fmt_price(q['price'])}</div>"
        f"<div class='d' style='color:{col}'>{arrow} {q['chg']:+,.2f} ({q['pct']:+.2f}%)</div>"
        f"<svg viewBox='0 0 100 30' preserveAspectRatio='none'>"
        f"<polygon points='0,30 {line} 100,30' fill='{col}' fill-opacity='.10'/>"
        f"<polyline points='{line}' fill='none' stroke='{col}' stroke-width='1.6' "
        f"vector-effect='non-scaling-stroke'/></svg></div>", unsafe_allow_html=True)


def video_card(v, key_prefix):
    with st.container(border=True):
        st.image(v["thumb"], width="stretch")
        st.markdown(f"**[{esc(v['title'])}]({safe_url(v['link'])})**")
        meta = [v["channel"], news.ago(v["published"], now), youtube.views_label(v["views"])]
        st.caption(esc(" · ".join(m for m in meta if m)))
        st.button("▶ Play here", key=f"{key_prefix}_{v['id']}", on_click=play, args=(v,),
                  width="stretch")


def price_figure(df, sym, title, rng, style="Candles", show_ma=True, show_rsi=False):
    """Candles/line + optional moving averages, volume and RSI, sharing one time axis."""
    daily = markets.RANGES[rng][1] in ("1d", "1wk")
    if not daily:  # intraday: readable labels like "09 Dec 14:30" on a gap-free axis
        df = df.copy()
        df.index = df.index.strftime("%d %b %H:%M")
    has_vol = "Volume" in df and float(df["Volume"].fillna(0).sum()) > 0
    rows = 1 + has_vol + show_rsi
    heights = {1: [1.0], 2: [0.75, 0.25], 3: [0.62, 0.19, 0.19]}[rows]
    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                        row_heights=heights)
    if style == "Candles":
        fig.add_trace(go.Candlestick(x=df.index, open=df["Open"], high=df["High"],
                                     low=df["Low"], close=df["Close"], name=sym), 1, 1)
    else:
        fig.add_trace(go.Scatter(x=df.index, y=df["Close"], mode="lines", name=sym,
                                 line=dict(width=2)), 1, 1)
    if show_ma and daily:
        for n, dash in ((20, "dot"), (50, "dash")):
            if len(df) > n:
                fig.add_trace(go.Scatter(x=df.index, y=df["Close"].rolling(n).mean(),
                                         mode="lines", name=f"{n}-bar avg",
                                         line=dict(width=1.3, dash=dash)), 1, 1)
    r = 2
    if has_vol:
        up = df["Close"] >= df["Open"]
        fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume", showlegend=False,
                             marker_color=["#16a34a" if u else "#dc2626" for u in up],
                             opacity=0.6), r, 1)
        fig.update_yaxes(title_text="Volume", row=r, col=1)
        r += 1
    if show_rsi:
        fig.add_trace(go.Scatter(x=df.index, y=markets.rsi(df["Close"].astype(float)),
                                 mode="lines", name="RSI 14", line=dict(width=1.4)), r, 1)
        for lvl in (70, 30):
            fig.add_hline(y=lvl, line_dash="dot", line_width=1, opacity=0.5, row=r, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=r, col=1)
    fig.update_layout(height=420 + 120 * (rows - 1), margin=dict(l=10, r=10, t=40, b=10),
                      xaxis_rangeslider_visible=False, hovermode="x unified",
                      legend=dict(orientation="h", y=1.06, x=0),
                      title=dict(text=title, x=0, font=dict(size=15)))
    if daily:
        fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])])
    else:
        fig.update_xaxes(type="category", nticks=8)
    return fig


def show_stats(df, rng, sym, key):
    s = markets.stats(df, rng)
    m = st.columns(4)
    m[0].metric(f"Return ({rng})", f"{s['return']:+.2f}%")
    m[1].metric("High", markets.fmt_price(s["high"]))
    m[2].metric("Low", markets.fmt_price(s["low"]))
    m[3].metric("Volatility (annualised)", f"{s['vol']:.1f}%" if "vol" in s else "—",
                help="Std. dev. of log returns × √(bars per year). Needs 1M range or longer.")
    st.download_button("Download this data (CSV)", df.to_csv().encode(), key=key,
                       file_name=f"{sym.replace('^', '')}_{rng}.csv", mime="text/csv")


@st.dialog("Chart", width="large")
def chart_dialog(sym, label):
    st.markdown(f"### {esc(label)}  :gray[{esc(sym)}]")
    c1, c2, c3, c4 = st.columns([4.2, 2, 1.8, 1])
    rng = c1.segmented_control("Range", list(markets.RANGES), default="1D", key="dlg_rng") or "1D"
    style = c2.segmented_control("Style", ["Candles", "Line"], default="Candles",
                                 key="dlg_style") or "Candles"
    daily = markets.RANGES[rng][1] in ("1d", "1wk")
    show_ma = c3.toggle("20/50 averages", value=daily, key="dlg_ma", disabled=not daily)
    show_rsi = c4.toggle("RSI", value=False, key="dlg_rsi")
    df, err = load_history(sym, rng)
    if err or df is None or df.empty:
        st.info(f"No chart data for {sym} right now." + (f" `{err}`" if err else ""))
        return
    st.plotly_chart(price_figure(df, sym, f"{label} · {rng}", rng, style, show_ma, show_rsi),
                    width="stretch", key="dlg_chart")
    show_stats(df, rng, sym, key="dl_dlg")
    st.caption("Drag on the chart to zoom, double-click to reset. 1D/2D use 5-minute candles; "
               "Yahoo data can lag a few minutes.")


def chart_button(sym, label, prefix):
    """Small 'Chart' link under a tile. Opens the pop-up on the next full run."""
    if st.button("Chart", key=f"{prefix}_{sym}", type="tertiary",
                 icon=":material/candlestick_chart:"):
        st.session_state["open_chart"] = (sym, label)
        st.rerun()


def open_pending_chart():
    pending = st.session_state.pop("open_chart", None)
    if pending:
        chart_dialog(*pending)


# ============================================================ OVERVIEW
def card(key):
    """A white rounded panel (dark-navy in dark mode). Styled in CSS by its key."""
    return st.container(key=f"card_{key}")


def card_head(icon, title, page=None, label="View all"):
    head = f"<div class='ch'>{icon}<span>{html_esc(title)}</span></div>"
    if page is None:
        st.markdown(head, unsafe_allow_html=True)
        return
    with st.container(horizontal=True, vertical_alignment="center", gap="small", wrap=False):
        st.markdown(head, unsafe_allow_html=True, width="stretch")
        st.page_link(page, label=f"{label} →", width="content")


def ago_long(dt):
    if not dt:
        return ""
    secs = int((now - dt).total_seconds())
    if secs < 3600:
        return f"{max(secs // 60, 1)} min ago"
    if secs < 86400:
        h = secs // 3600
        return f"{h} hour{'s' if h > 1 else ''} ago"
    d = secs // 86400
    return f"{d} day{'s' if d > 1 else ''} ago" if d < 7 else dt.strftime("%d %b")


SHORT_CAT = {"India markets": "Markets", "Global markets": "Global", "Central banks & rates": "Rates",
             "Economy & macro": "Economy", "Commodities & energy": "Commodities",
             "Currencies": "Currencies", "Companies & earnings": "Corporate", "Deals & IPOs": "Deals",
             "Banking, funds & regulation": "Banking", "Crypto": "Crypto", OTHER: "News"}
CAT_COLOR = {"Markets": "#1e3a6e", "Global": "#0e7490", "Rates": "#7c3aed", "Economy": "#b45309",
             "Commodities": "#a16207", "Currencies": "#047857", "Corporate": "#334155",
             "Deals": "#be185d", "Banking": "#1d4ed8", "Crypto": "#c2410c", "News": "#475569"}
ICON = {k: f"<svg viewBox='0 0 24 24' width='22' height='22' fill='none' stroke='currentColor' "
           f"stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>{v}</svg>"
        for k, v in {
            "chart": "<path d='M4 20V10M10 20V4M16 20v-7M22 20H2'/>",
            "news": "<rect x='3' y='4' width='18' height='16' rx='2'/><path d='M7 8h10M7 12h10M7 16h6'/>",
            "cal": "<rect x='3' y='5' width='18' height='16' rx='2'/><path d='M3 10h18M8 3v4M16 3v4'/>",
            "bulb": "<path d='M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z'/>",
            "mail": "<rect x='3' y='5' width='18' height='14' rx='2'/><path d='m3 7 9 6 9-6'/>",
            "play": "<rect x='2' y='5' width='20' height='14' rx='4'/><path d='m10 9 5 3-5 3z' fill='currentColor'/>",
            "flame": "<path d='M12 3s5 4.5 5 9a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5 0 2 1 3 2 3 0-3 1-5.5 1-7.5z'/>",
            "star": "<path d='m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z'/>",
        }.items()}


def country_of(title):
    t = title.lower()
    if "india" in t or "rbi" in t or "union budget" in t:
        return "IN"
    if t.startswith("us ") or " us " in t or "fed " in t:
        return "US"
    return "GL"


def page_overview():
    hour = now.hour
    greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    name = st.query_params.get("name", USER_NAME)
    h1, h2 = st.columns([3, 2], vertical_alignment="center")
    h1.markdown(f"<div class='hello'>{greet}{', ' + html_esc(name) if name else ''}</div>"
                f"<div class='sub'>Here's your daily finance briefing for "
                f"<b>{now.strftime('%A, %d %B')}</b></div>", unsafe_allow_html=True)
    query = h2.text_input("Search", placeholder="Search stocks, news, articles, videos…",
                          label_visibility="collapsed", key="ov_search", icon=":material/search:",
                          autocomplete="off").strip()

    stories, _, fetched = get_news()
    posts, _, _ = get_reads()
    videos, _, _ = get_videos()

    if query:
        search_results(query, stories, posts, videos)

    # ---------------------------------------------------------- market snapshot
    snapshot_syms = [("Nifty 50", "^NSEI"), ("Sensex", "^BSESN"), ("Bank Nifty", "^NSEBANK"),
                     ("India VIX", "^INDIAVIX"), ("USD/INR", "USDINR=X"), ("Gold ($/oz)", "GC=F")]
    world = [("S&P 500", "^GSPC"), ("Nasdaq", "^IXIC"), ("FTSE", "^FTSE"), ("Nikkei", "^N225"),
             ("Hang Seng", "^HSI"), ("Brent", "BZ=F"), ("US 10Y", "^TNX"), ("Bitcoin", "BTC-USD")]

    with card("snap"):
        @st.fragment(run_every=every if auto else None)
        def snapshot():
            snap, err = load_snapshot(all_syms)
            status = markets.market_status(datetime.now(IST))
            ups = sum(snap[s]["pct"] > 0 for _, s in world[:5] if s in snap)
            mood = "Mixed" if 1 < ups < 4 else "Positive" if ups >= 4 else "Negative"
            c1, c2 = st.columns([1.4, 2], vertical_alignment="center")
            c1.markdown(f"<div class='ch'>{ICON['chart']}<span>Market snapshot</span></div>",
                        unsafe_allow_html=True)
            c2.markdown(f"<div class='rs'>{markets.nse_clock(datetime.now(IST))} · London "
                        f"{'open' if status['London'] else 'closed'} · New York "
                        f"{'open' if status['New York'] else 'closed'} · Global mood: <b>{mood}</b></div>",
                        unsafe_allow_html=True)
            if not snap:
                st.warning("Couldn't reach Yahoo Finance just now. It will retry on the next refresh.")
                return
            for col, (lbl, sym) in zip(st.columns(6), snapshot_syms):
                with col:
                    tile(lbl, sym, snap.get(sym))
                    if snap.get(sym):
                        chart_button(sym, lbl, "ov")
            parts = [f"{lbl} <b class='{'up' if snap[s]['pct'] >= 0 else 'dn'}'>{snap[s]['pct']:+.2f}%</b>"
                     for lbl, s in world if s in snap]
            st.markdown(f"<div class='glob'><span>Global</span>{' · '.join(parts)}</div>",
                        unsafe_allow_html=True)
        snapshot()
    open_pending_chart()

    # ---------------------------------------------------------- stories · events · concept
    c1, c2, c3 = st.columns([1.4, 1.05, 1], gap="medium")
    with c1, card("stories"):
        card_head(ICON["news"], "Top stories", PAGES.get("news"))
        top = [s for s in stories if s["published"] and s["published"] >= now - timedelta(hours=24)
               and s["category"] != OTHER]
        top.sort(key=lambda s: (s["coverage"], s["published"]), reverse=True)
        rows = []
        for it in top[:5]:
            cat = SHORT_CAT.get(it["category"], "News")
            img = (f"<img src='{html_esc(it['image'])}' alt='' loading='lazy' style='background:{CAT_COLOR[cat]}'>"
                   if it.get("image") else
                   f"<div class='ph' style='background:{CAT_COLOR[cat]}'>{cat[:1]}</div>")
            more = f" · {it['coverage']} outlets" if it["coverage"] > 1 else ""
            rows.append(f"<a class='st' href='{html_esc(it['link'])}' target='_blank' rel='noopener'>{img}"
                        f"<div><b>{html_esc(it['title'])}</b><small>{cat} · {ago_long(it['published'])}{more}"
                        f"</small></div></a>")
        st.markdown(f"<div class='list'>{''.join(rows)}</div>" if rows else
                    "<p class='muted'>No stories from the last 24 hours yet.</p>",
                    unsafe_allow_html=True)

    with c2, card("events"):
        card_head(ICON["cal"], "Coming up", PAGES.get("calendar"), "All")
        today = now.date()
        upcoming = [(date.fromisoformat(d), t, k) for d, t, k in EVENTS if date.fromisoformat(d) >= today]
        rows = []
        for d, title, kind in upcoming[:5]:
            gap = (d - today).days
            when = "Today" if gap == 0 else "Tomorrow" if gap == 1 else f"in {gap} days"
            cc = country_of(title)
            short = re.sub(r"\s*\(.*?\)", "", title).replace(" inflation for ", " inflation · ")
            rows.append(f"<div class='ev'><span class='dt'>{d.strftime('%b %d')}</span>"
                        f"<span class='cc cc-{cc}'>{cc if cc != 'GL' else '🌐'}</span>"
                        f"<div><b>{html_esc(short)}</b><small>{when}</small></div></div>")
        st.markdown(f"<div class='list'>{''.join(rows)}</div>" if rows else
                    "<p class='muted'>No events listed. Add dates to EVENTS in sources.py.</p>",
                    unsafe_allow_html=True)

    with c3, card("concept"):
        card_head(ICON["bulb"], "Concept of the day")
        off = st.session_state.get("concept_offset", 0)
        c = CONCEPTS[(now.date().toordinal() + off) % len(CONCEPTS)]
        st.markdown(f"<div class='cc-box'><span class='tag'>{html_esc(c['tag'])}</span>"
                    f"<h4>{html_esc(c['title'])}</h4><p>{html_esc(c['explain'])}</p>"
                    f"<p class='q'><b>Question:</b> {html_esc(c['q'])}</p></div>", unsafe_allow_html=True)
        with st.expander("Answer & why it matters"):
            st.markdown(f"**Answer:** {esc(c['a'])}")
            st.markdown(f"**Why it matters:** {esc(c['why'])}")
        with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
            if st.button("Another concept", type="tertiary", icon=":material/refresh:"):
                st.session_state["concept_offset"] = off + 1
                st.rerun()
            st.page_link(PAGES["concepts"], label="All concepts →")

    # ---------------------------------------------------------- newsletters · videos
    c1, c2 = st.columns([1, 1.35], gap="medium")
    with c1, card("reads"):
        card_head(ICON["mail"], "Newsletters", PAGES.get("newsletters"))
        fresh = [p for p in posts if p["published"] and p["published"] >= now - timedelta(hours=72)][:3]
        palette = ["#be123c", "#0284c7", "#111827", "#1e3a6e", "#047857", "#7c3aed", "#b45309"]
        rows = []
        for p in fresh:
            colr = palette[sum(map(ord, p["source"])) % len(palette)]
            rows.append(f"<a class='nl' href='{html_esc(p['link'])}' target='_blank' rel='noopener'>"
                        f"<span class='av' style='background:{colr}'>{html_esc(p['source'][:1].upper())}</span>"
                        f"<div><b>{html_esc(p['source'])}</b> – {html_esc(p['title'])}"
                        f"<small>{ago_long(p['published'])}</small></div></a>")
        st.markdown(f"<div class='list'>{''.join(rows)}</div>" if rows else
                    "<p class='muted'>Nothing new in the last 3 days.</p>",
                    unsafe_allow_html=True)

    with c2, card("videos"):
        card_head(ICON["play"], "YouTube", PAGES.get("youtube"))
        fresh_v = [v for v in videos if not v["short"] and v["published"]
                   and v["published"] >= now - timedelta(days=4)][:3]
        cells = "".join(
            f"<a class='vd' href='{html_esc(v['link'])}' target='_blank' rel='noopener'>"
            f"<img src='{html_esc(v['thumb'])}' alt='' loading='lazy'>"
            f"<b>{html_esc(v['channel'])}</b><span>{html_esc(v['title'])}</span>"
            f"<small>{ago_long(v['published'])}</small></a>" for v in fresh_v)
        st.markdown(f"<div class='vgrid'>{cells}</div>" if cells else
                    "<p class='muted'>No new uploads in the last 4 days.</p>", unsafe_allow_html=True)

    # ---------------------------------------------------------- what moved (full width)
    with card("moved"):
        @st.fragment(run_every=every if auto else None)
        def moved():
            card_head(ICON["flame"], "What moved today", PAGES.get("markets"), "Markets")
            a, b = st.columns([1, 1.15], gap="large")
            with a:
                sec, _ = load_snapshot(sector_syms)
                heatmap(sec)
            with b:
                movers(5)
        moved()

    # ---------------------------------------------------------- my watchlist (bottom, full width)
    with card("watch"):
        @st.fragment(run_every=every if auto else None)
        def my_watchlist():
            card_head(ICON["star"], "My watchlist")
            snap, _ = load_snapshot(all_syms)
            items = [(w.replace(".NS", "").replace(".BO", ""), w) for w in watchlist]
            if not items:
                st.markdown("<p class='muted'>Add stocks under 'Watchlist & sources' in the sidebar.</p>",
                            unsafe_allow_html=True)
                return
            for row in chunks(items, 6):
                for col, (lbl, sym) in zip(st.columns(6), row):
                    with col:
                        tile(lbl, sym, snap.get(sym))
                        if snap.get(sym):
                            chart_button(sym, lbl, "wl")
        my_watchlist()
    open_pending_chart()

    keep_news_fresh(fetched)


def search_results(q, stories, posts, videos):
    ql = q.lower()
    with card("search"):
        card_head(ICON["news"], f"Results for “{q}”")
        sym = q.upper().replace(" ", "")
        guess = sym if ("." in sym or sym.startswith("^") or "=" in sym) else f"{sym}.NS"
        if re.fullmatch(r"[\^A-Z0-9&.=\-]{2,20}", sym):
            if st.button(f"Open chart for {guess}", icon=":material/candlestick_chart:", type="tertiary"):
                st.session_state["open_chart"] = (guess, guess)
                st.rerun()
        hits = ([("News", s["title"], s["link"], s["source"]) for s in stories
                 if ql in (s["title"] + " " + s["summary"]).lower()][:6]
                + [("Newsletter", p["title"], p["link"], p["source"]) for p in posts
                   if ql in (p["title"] + " " + p["summary"]).lower()][:4]
                + [("Video", v["title"], v["link"], v["channel"]) for v in videos
                   if ql in v["title"].lower()][:4])
        concepts = [c for c in CONCEPTS if ql in (c["title"] + " " + c["explain"]).lower()][:3]
        for kind, title, link, src in hits:
            st.markdown(f":gray[{kind}] · **[{esc(title)}]({safe_url(link)})** :gray[· {esc(src)}]")
        for c in concepts:
            st.markdown(f":gray[Concept] · **{esc(c['title'])}**: {esc(c['explain'])}")
        if not hits and not concepts:
            st.caption("Nothing found in today's news, newsletters, videos or concepts.")


# ============================================================ MARKETS
def page_markets():
    st.markdown("## Markets")

    @st.fragment(run_every=every if auto else None)
    def board():
        snap, err = load_snapshot(all_syms)
        st.caption(markets.nse_clock(now) + f" · updated {datetime.now(IST).strftime('%I:%M:%S %p')} IST"
                   + (f" · refreshing every {every}s" if auto else " · auto-refresh off"))
        if err or not snap:
            st.warning("Couldn't reach Yahoo Finance just now. It will retry on the next refresh."
                       + (f"\n\n`{err}`" if err else ""))
            return
        groups = dict(MARKET_GROUPS)
        if watchlist:
            groups["My watchlist"] = [(w.replace(".NS", "").replace(".BO", ""), w) for w in watchlist]
        for gname, rows in groups.items():
            st.markdown(f"#### {gname}")
            for row in chunks(rows, 5):
                for col, (lbl, sym, *_) in zip(st.columns(5), row):
                    q = snap.get(sym)
                    with col:
                        tile(lbl, sym, q)
                        if q:
                            chart_button(sym, lbl, "mk")
        st.markdown("#### Sectors and movers")
        c1, c2 = st.columns([1, 1], gap="large")
        with c1:
            sec, _ = load_snapshot(sector_syms)
            heatmap(sec)
        with c2:
            movers(8)
        with st.expander("Table view: every instrument, sortable"):
            rows = [{"Name": label_of.get(s, s), "Symbol": s, "Price": q["price"],
                     "Change %": round(q["pct"], 2),
                     "From 3M high %": round((q["price"] / q["high_3m"] - 1) * 100, 2),
                     "3M high": q["high_3m"], "3M low": q["low_3m"]}
                    for s, q in snap.items()]
            st.dataframe(rows, hide_index=True, width="stretch",
                         column_config={k: st.column_config.NumberColumn(format="%.2f")
                                        for k in ("Price", "3M high", "3M low")})
        st.caption("Yahoo Finance via yfinance · quotes may lag a few minutes · "
                   "market hours ignore exchange holidays")

    board()
    open_pending_chart()
    st.divider()
    st.markdown("#### Chart")

    @st.fragment(run_every=every if auto else None)
    def chart_panel():
        names = {**{s: f"{l}  ({s})" for s, l in label_of.items()},
                 **{w: w for w in watchlist if w not in label_of}}
        c1, c2, c3 = st.columns([2, 1.3, 1.7])
        pick = c1.selectbox("Instrument", list(names), format_func=names.get, key="chart_pick")
        custom = c2.text_input("…or any Yahoo symbol", placeholder="TMPV.NS, AAPL",
                               key="chart_custom").strip().upper()
        cmp_opts = ["None"] + list(names)
        cmp = c3.selectbox("Compare with", cmp_opts, key="chart_cmp",
                           format_func=lambda s: s if s == "None" else names.get(s, s))
        sym = custom or pick
        c4, c5, c6, c7 = st.columns([3, 2, 1.6, 1.4])
        rng = c4.segmented_control("Range", list(markets.RANGES), default="6M", key="chart_rng") or "6M"
        style = c5.segmented_control("Style", ["Candles", "Line"], default="Candles",
                                     key="chart_style") or "Candles"
        daily = markets.RANGES[rng][1] in ("1d", "1wk")
        show_ma = c6.toggle("20/50 averages", value=daily, key="chart_ma", disabled=not daily)
        show_rsi = c7.toggle("RSI", value=False, key="chart_rsi")

        df, err = load_history(sym, rng)
        if err or df is None or df.empty:
            st.info(f"No chart data for {sym} right now." + (f" `{err}`" if err else ""))
            return
        title = names.get(sym, sym)

        if cmp != "None" and cmp != sym:
            df2, _ = load_history(cmp, rng)
            fig = go.Figure()
            for s, d in ((sym, df), (cmp, df2)):
                if d is not None and not d.empty:
                    base = d["Close"].iloc[0]
                    fig.add_trace(go.Scatter(x=d.index, y=(d["Close"] / base - 1) * 100,
                                             mode="lines", name=names.get(s, s), line=dict(width=2)))
            fig.update_layout(height=480, yaxis_title="% change", hovermode="x unified",
                              margin=dict(l=10, r=10, t=40, b=10),
                              legend=dict(orientation="h", y=1.08, x=0),
                              title=dict(text=f"Performance over {rng}", x=0, font=dict(size=15)))
            if daily:
                fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])])
            st.plotly_chart(fig, width="stretch")
        else:
            fig = price_figure(df, sym, title, rng, style, show_ma, show_rsi)
            st.plotly_chart(fig, width="stretch")

        show_stats(df, rng, sym, key="dl_main")

    chart_panel()


# ============================================================ NEWS
def page_news():
    st.markdown("## News")
    stories, n_health, fetched = get_news()
    c1, c2, c3 = st.columns([3, 2, 2])
    q = c1.text_input("Search headlines", placeholder="HDFC, tariffs, gold, Fed…")
    window = c2.segmented_control("Window", ["6h", "24h", "3d", "All"], default="24h",
                                  key="news_win") or "24h"
    order = c3.segmented_control("Sort", ["Most covered", "Latest"], default="Most covered",
                                 key="news_sort") or "Latest"
    cutoff = {"6h": 6, "24h": 24, "3d": 72}.get(window)
    view = [s for s in stories
            if (not cutoff or (s["published"] and s["published"] >= now - timedelta(hours=cutoff)))
            and (not q or q.lower() in (s["title"] + " " + s["summary"]).lower())]
    if order == "Most covered":
        view.sort(key=lambda s: (s["coverage"], s["published"] or EPOCH), reverse=True)

    counts = {c: 0 for c in list(CATEGORIES) + [OTHER]}
    for s in view:
        counts[s["category"]] += 1
    sections = ["All sections"] + [c for c in counts if counts[c]]
    pick = st.pills("Section", sections, default="All sections",
                    format_func=lambda c: c if c == "All sections" else f"{c} · {counts[c]}",
                    label_visibility="collapsed") or "All sections"

    if not stories:
        st.warning("No headlines loaded. Check your internet connection, then press "
                   "'Refresh everything now' in Settings.")
    elif not view:
        st.info("Nothing matches. Widen the window or clear the search.")
    elif pick == "All sections":
        cols = st.columns(2, gap="large")
        for i, cat in enumerate([c for c in CATEGORIES if counts[c]]):
            items = [s for s in view if s["category"] == cat]
            with cols[i % 2]:
                st.markdown(f"#### {cat}  :gray[{len(items)}]")
                for it in items[:5]:
                    render_story(it)
                if len(items) > 5:
                    with st.expander(f"{len(items) - 5} more"):
                        for it in items[5:40]:
                            render_story(it)
        if counts[OTHER]:
            with st.expander(f"Uncategorised ({counts[OTHER]}): finance-adjacent, no keyword match"):
                for it in [s for s in view if s["category"] == OTHER][:60]:
                    render_story(it)
    else:
        for it in [s for s in view if s["category"] == pick][:150]:
            render_story(it)
    st.caption(f"{len(stories)} stories from {sum(h['ok'] for h in n_health)} feeds · "
               f"fetched {fetched.strftime('%I:%M %p')} IST · refreshes every 10 min")
    keep_news_fresh(fetched)


# ============================================================ NEWSLETTERS
def page_newsletters():
    st.markdown("## Newsletters")
    posts, r_health, r_fetched = get_reads()
    regions = ["All"] + sorted({f.get("region") or "Other" for f in read_feeds})
    c1, c2 = st.columns([2, 3])
    mode = c1.segmented_control("View", ["Latest", "By source"], default="Latest") or "Latest"
    region = c2.pills("Region", regions, default="All", label_visibility="collapsed") or "All"
    posts_r = [p for p in posts if region == "All" or p["region"] == region]
    fresh = now - timedelta(hours=24)

    if not posts:
        st.warning("No newsletters loaded yet. Check your connection and refresh.")
    elif mode == "Latest":
        recent = [p for p in posts_r if p["published"] and p["published"] >= now - timedelta(days=14)]
        st.caption(f"{sum(p['published'] >= fresh for p in recent)} new in the last 24 hours")
        for p in recent[:80]:
            tag = " · :green[new today]" if p["published"] >= fresh else ""
            st.markdown(f"**[{esc(p['title'])}]({safe_url(p['link'])})**  \n"
                        f":gray[{esc(p['source'])} · {news.ago(p['published'], now)}]{tag}")
            if p["summary"]:
                st.caption(esc(p["summary"]))
    else:
        ok = {h["name"]: h for h in r_health}
        cols = st.columns(2, gap="medium")
        shown = [f for f in read_feeds if region == "All" or f.get("region") == region]
        for i, f in enumerate(shown):
            with cols[i % 2].container(border=True):
                st.markdown(f"**{esc(f['name'])}**  \n:gray[{esc(f.get('about', ''))}]")
                mine = [p for p in posts if p["feed"] == f["name"]][:4]
                if not mine:
                    why = ok.get(f["name"], {}).get("error", "")
                    st.caption("Couldn't load this feed right now." + (f" ({esc(why)})" if why else ""))
                for p in mine:
                    d = p["published"].strftime("%d %b") if p["published"] else ""
                    st.markdown(f"- [{esc(p['title'])}]({safe_url(p['link'])}) :gray[{d}]")
    st.caption(f"Fetched {r_fetched.strftime('%I:%M %p')} IST · refreshes every 15 min")


# ============================================================ YOUTUBE
def page_youtube():
    st.markdown("## YouTube")
    videos, _, v_fetched = get_videos()
    playing = st.session_state.get("playing")
    if playing:
        st.video(playing["url"])
        c1, c2 = st.columns([4, 1])
        c1.markdown(f"**{esc(playing['title'])}**  \n:gray[{esc(playing['channel'])}]")
        if c2.button("Close player", width="stretch"):
            st.session_state.pop("playing", None)
            st.rerun()
        st.divider()

    view = st.segmented_control("View", ["Latest uploads", "Playlists"], default="Latest uploads",
                                key="yt_view", label_visibility="collapsed") or "Latest uploads"
    if view == "Playlists":
        playlists, _ = get_playlists()
        if not playlists:
            st.info("No playlists yet. Paste a playlist link under 'Watchlist & sources' in the sidebar.")
        for p in playlists:
            st.markdown(f"#### {esc(p['title'])}")
            st.caption(" · ".join(x for x in [esc(p.get("about", "")),
                                               f"[Open full playlist on YouTube](https://www.youtube.com/playlist?list={p['id']})"] if x))
            if not p["videos"]:
                st.caption("Couldn't load this playlist right now.")
                continue
            cols = st.columns(4)
            for i, v in enumerate(p["videos"][:4]):
                with cols[i]:
                    video_card(v, f"pl{p['id'][-6:]}{i}")
            if len(p["videos"]) > 4:
                with st.expander(f"Next {len(p['videos']) - 4} videos"):
                    cols = st.columns(4)
                    for i, v in enumerate(p["videos"][4:]):
                        with cols[i % 4]:
                            video_card(v, f"pl{p['id'][-6:]}{i + 4}")
        st.caption("YouTube's free feed shows the first 15 videos of each playlist; "
                   "the full list opens on YouTube.")
        return

    names = list(dict.fromkeys(v["channel"] for v in videos))
    c1, c2, c3 = st.columns([3, 2, 2])
    vq = c1.text_input("Search videos", placeholder="DCF, budget, IPO…", key="vid_q")
    vwin = c2.segmented_control("Uploaded", ["7 days", "30 days", "All"], default="30 days",
                                key="vid_win") or "All"
    hide_shorts = c3.toggle("Hide Shorts", value=True, key="vid_shorts")
    pick_ch = st.pills("Channels", names, selection_mode="multi", default=names, key="vid_ch",
                       label_visibility="collapsed") if names else []
    days = {"7 days": 7, "30 days": 30}.get(vwin)
    vview = [v for v in videos
             if v["channel"] in pick_ch
             and not (hide_shorts and v["short"])
             and (not days or (v["published"] and v["published"] >= now - timedelta(days=days)))
             and (not vq or vq.lower() in v["title"].lower())]

    if not videos:
        st.warning("No videos loaded. Check your connection, or turn on 'Show source health'.")
    elif not vview:
        st.info("No videos match. Try 'All', turn Shorts on, or select more channels.")
    else:
        cols = st.columns(3)
        for i, v in enumerate(vview[:60]):
            with cols[i % 3]:
                video_card(v, "vid")
    with st.expander(f"Channels you follow ({len(yt_entries)})"):
        for c in YT_CHANNELS:
            st.markdown(f"**{esc(c['name'])}**: :gray[{esc(c.get('about', ''))}]")
        for r in saved_yt:
            st.markdown(f"**{esc(r)}**: :gray[added by you]")
        st.caption("Add more under 'Watchlist & sources' in the sidebar, "
                   "or permanently in YT_CHANNELS in sources.py.")
    st.caption(f"{len(videos)} videos · fetched {v_fetched.strftime('%I:%M %p')} IST · "
               "refreshes every 30 min")


# ============================================================ CALENDAR
def page_calendar():
    st.markdown("## Economic calendar")
    st.caption("Key dates for Indian and global markets. Add or update them in EVENTS in sources.py.")
    kinds = sorted({k for _, _, k in EVENTS})
    pick = st.pills("Type", kinds, selection_mode="multi", default=kinds,
                    label_visibility="collapsed", key="cal_kinds")
    show_past = st.toggle("Show past events", value=False, key="cal_past")
    today = now.date()
    month = None
    for d_iso, title, kind in EVENTS:
        d = date.fromisoformat(d_iso)
        if kind not in pick or (d < today and not show_past):
            continue
        if d.strftime("%B %Y") != month:
            month = d.strftime("%B %Y")
            st.markdown(f"#### {month}")
        gap = (d - today).days
        when = ("today" if gap == 0 else "tomorrow" if gap == 1 else
                f"in {gap} days" if gap > 0 else f"{-gap} days ago")
        a, b = st.columns([1, 6])
        a.markdown(f"**{d.strftime('%a %d')}**")
        b.markdown(f"{esc(title)}  \n:gray[{kind} · {when}]")


# ============================================================ CONCEPTS
def page_concepts():
    st.markdown("## Finance concepts")
    st.caption(f"{len(CONCEPTS)} concepts. The Overview page shows one a day; browse all of them here.")
    tags = list(dict.fromkeys(c["tag"] for c in CONCEPTS))
    c1, c2 = st.columns([2, 3])
    q = c1.text_input("Search concepts", placeholder="repo, DCF, margin…", key="cc_q")
    pick = c2.pills("Topic", tags, selection_mode="multi", default=tags,
                    label_visibility="collapsed", key="cc_tags")
    shown = [c for c in CONCEPTS if c["tag"] in pick
             and (not q or q.lower() in (c["title"] + " " + c["explain"]).lower())]
    if not shown:
        st.info("No concepts match.")
    for c in shown:
        with st.expander(f"{c['title']}  ·  {c['tag']}"):
            st.markdown(esc(c["explain"]))
            st.markdown(f"**Why it matters:** {esc(c['why'])}")
            st.markdown(f"**Question:** {esc(c['q'])}")
            st.markdown(f"**Answer:** {esc(c['a'])}")


# ============================================================ navigation
HERE = Path(__file__).parent
_logo = next((p for p in (HERE / "assets" / "logo.svg", HERE / "logo.svg") if p.exists()), None)
_icon = next((p for p in (HERE / "assets" / "icon.svg", HERE / "icon.svg") if p.exists()), None)
if _logo:  # the app still runs if the logo files are missing
    st.logo(str(_logo), size="large", icon_image=str(_icon) if _icon else None)
PAGES = {
    "overview": st.Page(page_overview, title="Overview", icon=":material/dashboard:", default=True),
    "markets": st.Page(page_markets, title="Markets", icon=":material/candlestick_chart:", url_path="markets"),
    "news": st.Page(page_news, title="News", icon=":material/newspaper:", url_path="news"),
    "newsletters": st.Page(page_newsletters, title="Newsletters", icon=":material/mail:", url_path="newsletters"),
    "youtube": st.Page(page_youtube, title="YouTube", icon=":material/smart_display:", url_path="youtube"),
    "calendar": st.Page(page_calendar, title="Economic calendar", icon=":material/event:", url_path="calendar"),
    "concepts": st.Page(page_concepts, title="Finance concepts", icon=":material/school:", url_path="concepts"),
}
pg = st.navigation({
    "Daily essentials": [PAGES[k] for k in ("overview", "markets", "news", "newsletters", "youtube")],
    "Research & analysis": [PAGES["calendar"]],
    "Learn": [PAGES["concepts"]],
}, expanded=True)
pg.run()

if show_health:
    with st.sidebar:
        allh = get_news()[1] + get_reads()[1] + get_videos()[1] + get_playlists()[1]
        good = sum(h["ok"] for h in allh)
        st.caption(f"Source health: {good}/{len(allh)} feeds OK")
        for h in sorted(allh, key=lambda h: h["ok"]):
            mark = f":green[OK · {h['items']}]" if h["ok"] else ":red[failed]"
            st.markdown(f"{mark} {esc(h['name'])}"
                        + (f"  \n:gray[{esc(h['error'])}]" if h["error"] else ""))
