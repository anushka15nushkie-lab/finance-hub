"""
Everything you'd want to customise lives in this file:
  - NEWS_FEEDS   : where headlines come from
  - CATEGORIES   : how headlines get sorted (keyword rules)
  - READ_FEEDS   : newsletters / blogs for the "Daily reads" tab
  - YT_CHANNELS  : YouTube channels for the "Videos" tab
  - MARKET_GROUPS: tickers on the market board (Yahoo Finance symbols)
  - SECTORS      : NSE sector indices for the heatmap
  - NIFTY50      : stocks used for top gainers / losers
  - EVENTS       : key dates shown under "Coming up" on the Overview page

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
    {"name": "Aftermarket Report by Zerodha", "url": "https://aftermarketreport.zerodha.com/feed",
     "about": "Evening wrap of the day's Indian and global markets", "region": "India"},
    {"name": "In The Money by Zerodha", "url": "https://inthemoneybyzerodha.substack.com/feed",
     "about": "Trading concepts, frameworks and reality checks", "region": "India"},
    {"name": "Zerodha Varsity", "url": "https://zerodhavarsity.substack.com/feed",
     "about": "Investing, saving, habits and money psychology", "region": "India"},
    {"name": "Z-Connect by Zerodha", "url": "https://zerodha.com/z-connect/feed",
     "about": "Zerodha's blog: product, market-structure and SEBI rule changes", "region": "India"},
    {"name": "Finshots", "url": "https://finshots.in/archive/rss/",
     "about": "One finance/business story explained simply, every morning", "region": "India"},
    {"name": "The Valuation School Weekly", "url": "https://tvsweekly.substack.com/feed",
     "about": "Parth Verma's weekly finance + economy breakdowns", "region": "India"},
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

# ---------------------------------------------------------------- youtube
# "ref" can be a channel ID (UC...), a channel link, or an @handle.
# Channel IDs load fastest and never break; @handles are looked up automatically.
YT_CHANNELS = [
    {"name": "The Valuation School", "ref": "UCJTY6z_SrU39MIcJxEtmduA",
     "about": "Parth Verma: valuation, financial modelling, markets explained"},
    {"name": "Aswath Damodaran", "ref": "UCLvnJL8htRR1T9cbSccaoVw",
     "about": "NYU Stern professor: valuation and corporate finance classes"},
    {"name": "Zerodha", "ref": "UC59YUBhNLMkS2Q8NBWBGHAA",
     "about": "Zerodha: markets, trading and investing explainers"},
    {"name": "In The Money by Zerodha", "ref": "@InTheMoneybyZerodha",
     "about": "Zerodha's trading explainers, companion to the newsletter"},
    {"name": "CA Rachana Ranade", "ref": "UCe3qdG0A_gr-sEdat5y2twQ",
     "about": "Stock market and finance concepts, step by step"},
]

# YouTube playlists: whole courses to work through. Paste any playlist link (it contains "list=").
# YouTube's free feed shows the first 15 videos of each playlist.
YT_PLAYLISTS = [
    {"name": "Damodaran: Valuation (online class)",
     "ref": "https://www.youtube.com/playlist?list=PLUkh9m2BorqnKWu0g5ZUps_CbQ-JGtbI9",
     "about": "The full valuation course, from DCF basics to pricing"},
    {"name": "Damodaran: Foundations of Finance",
     "ref": "https://www.youtube.com/playlist?list=PLUkh9m2BorqndWimijiJ-VCAXjJUrzJQU",
     "about": "Time value, risk and return, the building blocks"},
    {"name": "Damodaran: Accounting for valuation",
     "ref": "https://www.youtube.com/playlist?list=PLUkh9m2BorqmKaLrNBjKtFDhpdFdi8f7C",
     "about": "Reading financial statements the way an analyst does"},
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

# NSE sector indices for the heatmap (Yahoo symbols). A symbol Yahoo doesn't carry is skipped.
SECTORS = [
    ("IT", "^CNXIT"), ("Bank", "^NSEBANK"), ("Fin services", "NIFTY_FIN_SERVICE.NS"),
    ("PSU Bank", "^CNXPSUBANK"), ("Pharma", "^CNXPHARMA"), ("Auto", "^CNXAUTO"),
    ("FMCG", "^CNXFMCG"), ("Energy", "^CNXENERGY"), ("Metal", "^CNXMETAL"),
    ("Realty", "^CNXREALTY"), ("Infra", "^CNXINFRA"), ("Media", "^CNXMEDIA"),
]

# Nifty 50 members (NSE list updated 9 Dec 2026). Reviewed every March and September:
# update from niftyindices.com when the index changes.
NIFTY50 = """ADANIENT ADANIPORTS APOLLOHOSP ASIANPAINT AXISBANK BSE BAJAJ-AUTO BAJFINANCE BAJAJFINSV
BEL BHARTIARTL CIPLA COALINDIA DRREDDY EICHERMOT ETERNAL GRASIM HCLTECH HDFCBANK HDFCLIFE HINDALCO
HINDUNILVR ICICIBANK ITC INFY INDIGO JSWSTEEL JIOFIN KOTAKBANK LT M&M MARUTI MAXHEALTH NTPC NESTLEIND
ONGC POWERGRID RELIANCE SBILIFE SHRIRAMFIN SBIN SUNPHARMA TCS TATACONSUM TMPV TATASTEEL TECHM TITAN
TRENT ULTRACEMCO""".split()

# Key dates (YYYY-MM-DD, India date). Sources: RBI MPC schedule 2026-27, Federal Reserve FOMC
# calendar, US BLS CPI schedule, MoSPI Advance Release Calendar 2026-27.
# Add new ones as they're announced (e.g. RBI's 2027-28 MPC dates come out around March).
EVENTS = [
    ("2026-12-10", "US Fed rate decision (Dec 8–9 meeting, ~12:30 AM IST)", "Central banks"),
    ("2026-12-10", "US CPI inflation for November (7 PM IST)", "Inflation"),
    ("2026-12-12", "India CPI inflation for November", "Inflation"),
    ("2027-01-12", "India CPI inflation for December", "Inflation"),
    ("2027-01-13", "US CPI inflation for December", "Inflation"),
    ("2027-01-28", "US Fed rate decision (Jan 26–27 meeting)", "Central banks"),
    ("2027-02-01", "Union Budget 2027-28 (expected)", "Policy"),
    ("2027-02-05", "RBI policy decision (MPC Feb 3–5)", "Central banks"),
    ("2027-02-11", "US CPI inflation for January", "Inflation"),
    ("2027-02-12", "India CPI inflation for January", "Inflation"),
    ("2027-02-26", "India GDP: Q3 FY27 + second advance estimate", "Growth"),
    ("2027-03-10", "US CPI inflation for February", "Inflation"),
    ("2027-03-12", "India CPI inflation for February", "Inflation"),
    ("2027-03-18", "US Fed rate decision (Mar 16–17 meeting)", "Central banks"),
    ("2027-04-13", "US CPI inflation for March", "Inflation"),
    ("2027-04-28", "US Fed rate decision (Apr 27–28 meeting)", "Central banks"),
    ("2027-05-12", "US CPI inflation for April", "Inflation"),
    ("2027-06-09", "US Fed rate decision (Jun 8–9 meeting)", "Central banks"),
    ("2027-06-10", "US CPI inflation for May", "Inflation"),
    ("2027-07-14", "US CPI inflation for June", "Inflation"),
    ("2027-07-28", "US Fed rate decision (Jul 27–28 meeting)", "Central banks"),
]

# Your name for the Overview greeting. Leave empty ("") for no name.
USER_NAME = "Anushka"

DEFAULT_WATCHLIST = "RELIANCE.NS, HDFCBANK.NS, ICICIBANK.NS, TCS.NS, INFY.NS, ITC.NS"
