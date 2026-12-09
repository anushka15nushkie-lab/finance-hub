"""
Everything you'd want to customise lives in this file:
  - NEWS_FEEDS   : where headlines come from
  - CATEGORIES   : how headlines get sorted (keyword rules)
  - READ_FEEDS   : newsletters / blogs for the "Daily reads" tab
  - MARKET_GROUPS: tickers on the market board (Yahoo Finance symbols)

To add a Substack, add its address + "/feed", e.g. https://kyla.substack.com/feed
To add an NSE stock, use its symbol + ".NS", e.g. RELIANCE.NS (BSE: ".BO")
"""
from urllib.parse import quote_plus


def gnews(query: str) -> str:
    """Google News RSS search. Supports OR, quotes and when:2d (last 2 days)."""
    return ("https://news.google.com/rss/search?q=" + quote_plus(query)
            + "&hl=en-IN&gl=IN&ceid=IN:en")


# ---------------------------------------------------------------- news feeds
# "hint" nudges every item from that feed toward one category.
NEWS_FEEDS = [
    # India market desks
    {"name": "Economic Times Markets", "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"},
    {"name": "Livemint Markets", "url": "https://www.livemint.com/rss/markets"},
    {"name": "Moneycontrol", "url": "https://www.moneycontrol.com/rss/latestnews.xml"},
    {"name": "Business Standard Markets", "url": "https://www.business-standard.com/rss/markets-106.rss"},
    # Global desks
    {"name": "CNBC", "url": "https://www.cnbc.com/id/100003114/device/rss/rss.html"},
    {"name": "CNBC Economy", "url": "https://www.cnbc.com/id/20910258/device/rss/rss.html"},
    {"name": "MarketWatch", "url": "https://feeds.content.dowjones.io/public/rss/mw_topstories"},
    {"name": "Google News", "url": gnews('site:reuters.com OR site:bloomberg.com markets when:1d'), "hint": "Global markets"},
    {"name": "Financial Times", "url": "https://www.ft.com/rss/home"},
    # Official sources
    {"name": "RBI press releases", "url": "https://www.rbi.org.in/pressreleases_rss.xml", "hint": "Central banks & rates"},
    {"name": "US Federal Reserve", "url": "https://www.federalreserve.gov/feeds/press_all.xml", "hint": "Central banks & rates"},
    # Google News topic searches: keep every section stocked from hundreds of outlets
    {"name": "Google News", "url": gnews('Sensex OR Nifty OR "Dalal Street" when:1d'), "hint": "India markets"},
    {"name": "Google News", "url": gnews('"Wall Street" OR "S&P 500" OR Nasdaq OR "global stocks" when:1d'), "hint": "Global markets"},
    {"name": "Google News", "url": gnews('RBI OR "Federal Reserve" OR ECB OR "Bank of Japan" interest rates when:2d'), "hint": "Central banks & rates"},
    {"name": "Google News", "url": gnews('inflation OR GDP OR "jobs report" OR PMI economy when:2d'), "hint": "Economy & macro"},
    {"name": "Google News", "url": gnews('"crude oil" OR gold OR OPEC OR copper prices when:1d'), "hint": "Commodities & energy"},
    {"name": "Google News", "url": gnews('rupee OR "dollar index" OR forex OR yen when:1d'), "hint": "Currencies"},
    {"name": "Google News", "url": gnews('quarterly results OR earnings profit company when:2d'), "hint": "Companies & earnings"},
    {"name": "Google News", "url": gnews('IPO OR merger OR acquisition OR "stake sale" when:2d'), "hint": "Deals & IPOs"},
    {"name": "Google News", "url": gnews('SEBI OR banks OR NBFC OR fintech OR "mutual fund" when:2d'), "hint": "Banking, funds & regulation"},
    {"name": "Google News", "url": gnews('bitcoin OR crypto OR ethereum when:1d'), "hint": "Crypto"},
]

# ---------------------------------------------------------------- categories
# A headline scores 3 points per keyword in its title and 1 per keyword in its
# summary; it lands in the highest-scoring category. Zero points = "Other".
# Order matters only to break ties.
CATEGORIES = {
    "India markets": [
        "nifty", "sensex", "nse", "bse", "dalal street", "bank nifty", "fii", "fiis", "dii",
        "fpi", "fpis", "midcap", "smallcap", "indian shares", "indian stocks", "indian equities",
        "d-street", "india inc"],
    "Global markets": [
        "wall street", "s&p 500", "s&p", "nasdaq", "dow", "dow jones", "ftse", "nikkei",
        "hang seng", "stoxx", "dax", "global stocks", "world stocks", "asian stocks",
        "european stocks", "us stocks", "equities", "stock market", "sell-off", "rally"],
    "Central banks & rates": [
        "rbi", "reserve bank", "federal reserve", "fed", "fomc", "powell", "ecb", "lagarde",
        "bank of england", "boe", "bank of japan", "boj", "pboc", "repo rate", "repo",
        "interest rate", "interest rates", "rate cut", "rate cuts", "rate hike", "monetary policy",
        "mpc", "bond yields", "treasury yields", "yields", "g-sec", "gilts", "treasuries", "liquidity"],
    "Economy & macro": [
        "gdp", "inflation", "cpi", "wpi", "payrolls", "jobs report", "unemployment", "recession",
        "pmi", "fiscal deficit", "current account", "budget", "trade deficit", "exports", "imports",
        "tariff", "tariffs", "economy", "economic", "growth", "imf", "world bank", "gst", "iip"],
    "Commodities & energy": [
        "oil", "crude", "brent", "wti", "opec", "gold", "silver", "copper", "natural gas", "lng",
        "commodity", "commodities", "metals", "aluminium", "steel prices", "coal"],
    "Currencies": [
        "rupee", "dollar", "dollar index", "forex", "currency", "currencies", "yen", "euro",
        "yuan", "sterling", "usd/inr", "exchange rate", "fx reserves"],
    "Companies & earnings": [
        "earnings", "results", "quarterly", "q1", "q2", "q3", "q4", "net profit", "profit",
        "revenue", "guidance", "dividend", "buyback", "margin", "ebitda", "outlook", "ceo",
        "shares jump", "shares fall", "shares surge", "shares slump", "stock jumps", "stock falls"],
    "Deals & IPOs": [
        "ipo", "ipos", "listing", "merger", "mergers", "acquisition", "acquire", "acquires",
        "takeover", "stake", "stake sale", "deal", "funding", "raises", "private equity",
        "venture capital", "qip", "block deal", "demerger", "spin-off"],
    "Banking, funds & regulation": [
        "sebi", "bank", "banks", "banking", "nbfc", "nbfcs", "lender", "lenders", "loan", "loans",
        "credit", "deposits", "fintech", "upi", "payments", "insurance", "irdai", "mutual fund",
        "mutual funds", "amc", "sip", "pension", "regulator", "circular", "sec"],
    "Crypto": [
        "bitcoin", "btc", "crypto", "cryptocurrency", "ethereum", "ether", "stablecoin",
        "stablecoins", "blockchain", "binance", "coinbase", "solana"],
}
OTHER = "Other"

# ---------------------------------------------------------------- daily reads
READ_FEEDS = [
    {"name": "The Daily Brief by Zerodha", "url": "https://thedailybrief.zerodha.com/feed",
     "about": "Zerodha's daily markets + business explainer", "region": "India"},
    {"name": "Z-Connect by Zerodha", "url": "https://zerodha.com/z-connect/feed",
     "about": "Zerodha's blog: product, market-structure and SEBI rule changes", "region": "India"},
    {"name": "Finshots", "url": "https://finshots.in/archive/rss/",
     "about": "One finance/business story explained simply, every morning", "region": "India"},
    {"name": "Capitalmind", "url": "https://www.capitalmind.in/feed/",
     "about": "Indian markets, macro and personal finance analysis", "region": "India"},
    {"name": "Musings on Markets (Damodaran)", "url": "https://aswathdamodaran.blogspot.com/feeds/posts/default",
     "about": "The valuation professor: valuation, risk, cost of capital", "region": "Global"},
    {"name": "Net Interest", "url": "https://www.netinterest.co/feed",
     "about": "Marc Rubinstein on banks, fintech and financial services", "region": "Global"},
    {"name": "Apricitas Economics", "url": "https://www.apricitas.io/feed",
     "about": "Chart-heavy deep dives on the economy", "region": "Global"},
    {"name": "Kyla Scanlon", "url": "https://kyla.substack.com/feed",
     "about": "Markets, economy and vibes, explained", "region": "Global"},
    {"name": "Noahpinion", "url": "https://www.noahpinion.blog/feed",
     "about": "Economics and policy commentary", "region": "Global"},
    {"name": "Of Dollars And Data", "url": "https://ofdollarsanddata.com/feed/",
     "about": "Investing and personal finance, backed by data", "region": "Global"},
]

# ---------------------------------------------------------------- markets
# (label, Yahoo symbol). "inverse": True means up is bad (shown red).
MARKET_GROUPS = {
    "India": [
        ("Nifty 50", "^NSEI"), ("Sensex", "^BSESN"), ("Bank Nifty", "^NSEBANK"),
        ("Nifty IT", "^CNXIT"), ("India VIX", "^INDIAVIX", {"inverse": True}),
    ],
    "United States": [
        ("S&P 500", "^GSPC"), ("Nasdaq", "^IXIC"), ("Dow Jones", "^DJI"),
        ("Russell 2000", "^RUT"), ("VIX", "^VIX", {"inverse": True}),
    ],
    "Europe & Asia": [
        ("FTSE 100", "^FTSE"), ("DAX", "^GDAXI"), ("Nikkei 225", "^N225"),
        ("Hang Seng", "^HSI"), ("Shanghai", "000001.SS"),
    ],
    "Commodities": [
        ("Gold", "GC=F"), ("Silver", "SI=F"), ("Brent crude", "BZ=F"),
        ("WTI crude", "CL=F"), ("Natural gas", "NG=F"), ("Copper", "HG=F"),
    ],
    "Currencies & rates": [
        ("USD/INR", "USDINR=X"), ("Dollar index", "DX-Y.NYB"), ("EUR/USD", "EURUSD=X"),
        ("USD/JPY", "USDJPY=X"), ("US 10Y yield %", "^TNX"),
    ],
    "Crypto": [("Bitcoin", "BTC-USD"), ("Ethereum", "ETH-USD")],
}

DEFAULT_WATCHLIST = "RELIANCE.NS, HDFCBANK.NS, ICICIBANK.NS, TCS.NS, INFY.NS, ITC.NS"
