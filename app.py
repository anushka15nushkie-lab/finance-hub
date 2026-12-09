"""Finance Hub: live markets, categorised global finance news, and daily reads.
Run with:  streamlit run app.py
"""
import re
from datetime import datetime, timedelta
from urllib.parse import urlparse

import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Finance Hub", page_icon="📈", layout="wide")

import markets  # noqa: E402
import news  # noqa: E402
from sources import (CATEGORIES, DEFAULT_WATCHLIST, MARKET_GROUPS, NEWS_FEEDS,  # noqa: E402
                     OTHER, READ_FEEDS)

IST = news.IST


# ============================================================ helpers
_MD = re.compile(r"([\\`*_{}\[\]()#+!|$~<>])")


def esc(text: str) -> str:
    """Escape markdown so headlines with $ or [ ] render as plain text."""
    return _MD.sub(r"\\\1", text or "")


def safe_url(url: str) -> str:
    return (url or "").replace(" ", "%20").replace("(", "%28").replace(")", "%29")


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


# ============================================================ cached loaders
@st.cache_data(ttl=600, show_spinner="Fetching headlines from all sources…")
def load_news(key):
    items, health = news.fetch_many(from_key(key))
    return news.build_stories(items), health, datetime.now(IST)


@st.cache_data(ttl=900, show_spinner="Fetching newsletters…")
def load_reads(key):
    items, health = news.fetch_many(from_key(key))
    epoch = datetime(1970, 1, 1, tzinfo=IST)
    items.sort(key=lambda i: i["published"] or epoch, reverse=True)
    return items, health, datetime.now(IST)


@st.cache_data(ttl=55, show_spinner=False)
def load_snapshot(symbols):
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


# ============================================================ sidebar
with st.sidebar:
    st.title("Finance Hub")
    auto = st.toggle("Live auto-refresh", value=True,
                     help="Markets refresh on the interval below; news every 10 min.")
    every = st.select_slider("Market refresh every", options=[30, 60, 120, 300], value=60,
                             format_func=lambda s: f"{s} s" if s < 60 else f"{s // 60} min")
    if st.button("Refresh everything now", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    saved_watch = st.query_params.get("watch", DEFAULT_WATCHLIST)
    watch_raw = st.text_input("My watchlist (Yahoo symbols)", value=saved_watch, key="watch",
                              help="NSE: add .NS (TCS.NS). BSE: .BO. US: plain (AAPL). "
                                   "Saved in the page link, so bookmark it.")
    if watch_raw != saved_watch:
        st.query_params["watch"] = watch_raw
    watchlist = [s.strip().upper() for s in watch_raw.split(",") if s.strip()][:20]

    st.divider()
    st.caption("Add a Substack or blog to Daily reads")
    new_src = st.text_input("Newsletter address", placeholder="e.g. kyla.substack.com",
                            label_visibility="collapsed")
    if st.button("Add newsletter", width="stretch", disabled=not new_src):
        url = to_feed_url(new_src)
        extra = st.session_state.setdefault("extra_reads", [])
        if url not in [f["url"] for f in extra + READ_FEEDS]:
            name = urlparse(url).netloc.replace("www.", "")
            extra.append({"name": name, "url": url, "about": "Added by you", "region": "Mine"})
        st.toast(f"Added {url}. To keep it permanently, add it to READ_FEEDS in sources.py.")
    health_box = st.container()

# ============================================================ header
now = datetime.now(IST)
st.title("Finance Hub")
status = markets.market_status(now)
st.markdown("  ·  ".join(f":{'green' if o else 'gray'}[●] {name} {'open' if o else 'closed'}"
                         for name, o in status.items())
            + f"  ·  :gray[{now.strftime('%a %d %b, %I:%M %p')} IST]")

tab_mkt, tab_news, tab_reads = st.tabs(["Markets", "News", "Daily reads"])

# ============================================================ MARKETS
label_of = {sym: lbl for rows in MARKET_GROUPS.values() for (lbl, sym, *_) in rows}
inverse = {sym for rows in MARKET_GROUPS.values() for (_, sym, *opt) in rows
           if opt and opt[0].get("inverse")}
all_syms = tuple(list(label_of) + [w for w in watchlist if w not in label_of])

with tab_mkt:
    @st.fragment(run_every=every if auto else None)
    def market_board():
        snap, err = load_snapshot(all_syms)
        if err or not snap:
            st.warning("Couldn't reach Yahoo Finance just now. It will retry on the next refresh."
                       + (f"\n\n`{err}`" if err else ""))
            return
        groups = dict(MARKET_GROUPS)
        if watchlist:
            groups["My watchlist"] = [(w.replace(".NS", "").replace(".BO", ""), w) for w in watchlist]
        for gname, rows in groups.items():
            st.subheader(gname)
            cols = st.columns(min(len(rows), 6))
            for i, (lbl, sym, *_) in enumerate(rows):
                q = snap.get(sym)
                with cols[i % len(cols)]:
                    if not q:
                        st.metric(lbl, "—", help=f"{sym}: no data (check the symbol)", border=True)
                        continue
                    st.metric(lbl, markets.fmt_price(q["price"]),
                              delta=f"{q['chg']:+,.2f} ({q['pct']:+.2f}%)",
                              delta_color="inverse" if sym in inverse else "normal",
                              chart_data=q["spark"], chart_type="area", border=True,
                              help=f"{sym} · 1-month sparkline · last bar {q['asof']}")
        with st.expander("Table view: every instrument, sortable"):
            rows = [{"Name": label_of.get(s, s), "Symbol": s, "Price": q["price"],
                     "Change %": round(q["pct"], 2),
                     "From 3M high %": round((q["price"] / q["high_3m"] - 1) * 100, 2),
                     "3M high": q["high_3m"], "3M low": q["low_3m"]}
                    for s, q in snap.items()]
            st.dataframe(rows, hide_index=True, width="stretch",
                         column_config={"Price": st.column_config.NumberColumn(format="%.2f"),
                                        "3M high": st.column_config.NumberColumn(format="%.2f"),
                                        "3M low": st.column_config.NumberColumn(format="%.2f")})
        st.caption(f"Yahoo Finance via yfinance · quotes may lag a few minutes · "
                   f"updated {datetime.now(IST).strftime('%I:%M:%S %p')} IST"
                   + (f" · refreshing every {every}s" if auto else " · auto-refresh off"))

    market_board()

    st.divider()
    st.subheader("Chart")

    @st.fragment(run_every=every if auto else None)
    def chart_panel():
        names = {**{s: f"{l}  ({s})" for s, l in label_of.items()},
                 **{w: w for w in watchlist if w not in label_of}}
        c1, c2 = st.columns([2, 1])
        pick = c1.selectbox("Instrument", list(names), format_func=names.get, key="chart_pick")
        custom = c2.text_input("…or any Yahoo symbol", placeholder="TATAMOTORS.NS, AAPL",
                               key="chart_custom").strip().upper()
        sym = custom or pick
        c3, c4, c5 = st.columns([3, 2, 2])
        rng = c3.segmented_control("Range", list(markets.RANGES), default="6M", key="chart_rng") or "6M"
        style = c4.segmented_control("Style", ["Candles", "Line"], default="Candles",
                                     key="chart_style") or "Candles"
        daily = markets.RANGES[rng][1] in ("1d", "1wk")
        show_ma = c5.toggle("20 & 50-bar averages", value=daily, key="chart_ma", disabled=not daily)

        df, err = load_history(sym, rng)
        if err or df is None or df.empty:
            st.info(f"No chart data for {sym} right now." + (f" `{err}`" if err else ""))
            return
        fig = go.Figure()
        if style == "Candles":
            fig.add_trace(go.Candlestick(x=df.index, open=df["Open"], high=df["High"],
                                         low=df["Low"], close=df["Close"], name=sym))
        else:
            fig.add_trace(go.Scatter(x=df.index, y=df["Close"], mode="lines", name=sym,
                                     line=dict(width=2)))
        if show_ma and daily:
            for n, dash in ((20, "dot"), (50, "dash")):
                if len(df) > n:
                    fig.add_trace(go.Scatter(x=df.index, y=df["Close"].rolling(n).mean(),
                                             mode="lines", name=f"{n}-bar avg",
                                             line=dict(width=1.3, dash=dash)))
        fig.update_layout(height=460, margin=dict(l=10, r=10, t=30, b=10),
                          xaxis_rangeslider_visible=False, hovermode="x unified",
                          legend=dict(orientation="h", y=1.08, x=0),
                          title=dict(text=names.get(sym, sym), x=0, font=dict(size=15)))
        if daily:
            fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])])
        else:
            fig.update_xaxes(type="category", nticks=8)
        st.plotly_chart(fig, width="stretch")

        s = markets.stats(df, rng)
        m = st.columns(4)
        m[0].metric(f"Return ({rng})", f"{s['return']:+.2f}%")
        m[1].metric("High", markets.fmt_price(s["high"]))
        m[2].metric("Low", markets.fmt_price(s["low"]))
        m[3].metric("Volatility (annualised)", f"{s['vol']:.1f}%" if "vol" in s else "—",
                    help="Std. dev. of log returns × √(bars per year). Needs 1M range or longer.")

    chart_panel()


# ============================================================ NEWS
def render_story(it, now):
    meta = f":gray[{esc(it['source'])} · {news.ago(it['published'], now)}]"
    if it.get("coverage", 1) > 1:
        meta += f" · :blue[covered by {it['coverage']} outlets]"
    st.markdown(f"**[{esc(it['title'])}]({safe_url(it['link'])})**  \n{meta}")
    if it.get("summary"):
        st.caption(esc(it["summary"]))


with tab_news:
    stories, n_health, fetched = load_news(feed_key(NEWS_FEEDS))
    c1, c2, c3 = st.columns([3, 2, 2])
    q = c1.text_input("Search headlines", placeholder="HDFC, tariffs, gold, Fed…")
    window = c2.segmented_control("Window", ["6h", "24h", "3d", "All"], default="24h") or "24h"
    order = c3.segmented_control("Sort", ["Most covered", "Latest"], default="Most covered") or "Latest"

    cutoff = {"6h": 6, "24h": 24, "3d": 72}.get(window)
    view = [s for s in stories
            if (not cutoff or (s["published"] and s["published"] >= now - timedelta(hours=cutoff)))
            and (not q or q.lower() in (s["title"] + " " + s["summary"]).lower())]
    epoch = datetime(1970, 1, 1, tzinfo=IST)
    if order == "Most covered":
        view.sort(key=lambda s: (s["coverage"], s["published"] or epoch), reverse=True)

    counts = {c: 0 for c in list(CATEGORIES) + [OTHER]}
    for s in view:
        counts[s["category"]] += 1
    sections = ["All sections"] + [c for c in counts if counts[c]]
    pick = st.pills("Section", sections, default="All sections",
                    format_func=lambda c: c if c == "All sections" else f"{c} · {counts[c]}",
                    label_visibility="collapsed") or "All sections"

    if not stories:
        st.warning("No headlines loaded. Check your internet connection, then press "
                   "'Refresh everything now' in the sidebar.")
    elif not view:
        st.info("Nothing matches. Widen the window or clear the search.")
    elif pick == "All sections":
        cols = st.columns(2, gap="large")
        shown = [c for c in CATEGORIES if counts[c]]
        for i, cat in enumerate(shown):
            items = [s for s in view if s["category"] == cat]
            with cols[i % 2]:
                st.subheader(f"{cat}  :gray[{len(items)}]")
                for it in items[:5]:
                    render_story(it, now)
                if len(items) > 5:
                    with st.expander(f"{len(items) - 5} more"):
                        for it in items[5:40]:
                            render_story(it, now)
        if counts[OTHER]:
            with st.expander(f"Uncategorised ({counts[OTHER]}): finance-adjacent, no keyword match"):
                for it in [s for s in view if s["category"] == OTHER][:60]:
                    render_story(it, now)
    else:
        for it in [s for s in view if s["category"] == pick][:150]:
            render_story(it, now)
    st.caption(f"{len(stories)} stories from {sum(h['ok'] for h in n_health)} feeds · "
               f"fetched {fetched.strftime('%I:%M %p')} IST · refreshes every 10 min")

    if auto:  # quietly re-run the page every 10 min so headlines stay fresh
        @st.fragment(run_every=600)
        def news_ticker():
            if (datetime.now(IST) - fetched).total_seconds() > 600:
                st.rerun()
        news_ticker()

# ============================================================ DAILY READS
with tab_reads:
    read_feeds = READ_FEEDS + st.session_state.get("extra_reads", [])
    posts, r_health, r_fetched = load_reads(feed_key(read_feeds))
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
                    st.caption("Couldn't load this feed right now." + (f" ({why})" if why else ""))
                for p in mine:
                    d = p["published"].strftime("%d %b") if p["published"] else ""
                    st.markdown(f"- [{esc(p['title'])}]({safe_url(p['link'])}) :gray[{d}]")
    st.caption(f"Fetched {r_fetched.strftime('%I:%M %p')} IST · refreshes every 15 min")

# ============================================================ source health
with health_box:
    st.divider()
    allh = n_health + r_health
    good = sum(h["ok"] for h in allh)
    with st.expander(f"Source health: {good}/{len(allh)} feeds OK"):
        for h in sorted(allh, key=lambda h: h["ok"]):
            mark = f":green[OK · {h['items']}]" if h["ok"] else ":red[failed]"
            st.markdown(f"{mark} {esc(h['name'])}"
                        + (f"  \n:gray[{esc(h['error'])}]" if h["error"] else ""))
