# Finance Hub

A live dashboard for finance students. It has three tabs:

- **Markets**: Nifty, Sensex, Bank Nifty, India VIX, the S&P 500, Nasdaq, FTSE, Nikkei, gold, crude, USD/INR, the US 10-year yield, Bitcoin and your own watchlist. Each tile shows the day's change and a one-month sparkline, and the tiles refresh every 60 seconds. Below them is a chart for any symbol, with candles, moving averages, and the return, high, low and volatility for the chosen range.
- **News**: headlines from about 20 feeds (ET, Mint, Moneycontrol, Business Standard, CNBC, MarketWatch, FT, Yahoo Finance, RBI, the Fed, and Google News topic searches). They're sorted into 10 sections: India markets, Global markets, Central banks & rates, Economy & macro, Commodities, Currencies, Earnings, Deals & IPOs, Banking & regulation, and Crypto. When several outlets run the same story, it's merged into one entry and labelled "covered by N outlets", so the biggest stories come first.
- **Daily reads**: the latest posts from The Daily Brief by Zerodha, Z-Connect, Finshots, Capitalmind, Damodaran, Net Interest, Apricitas, Kyla Scanlon, Noahpinion and Of Dollars And Data. You can add any Substack from the sidebar.

## 1. Run it on your laptop (about 10 minutes)

1. Install Python 3.11 or newer from python.org. On Windows, tick **"Add Python to PATH"** during setup.
2. Unzip this folder, open a terminal inside it (on Windows, type `cmd` in the folder's address bar), and run:
   ```
   pip install -r requirements.txt
   streamlit run app.py
   ```
3. Your browser opens at `http://localhost:8501`. Leave the terminal open and the page stays live. Press Ctrl+C to stop it.

## 2. Make it live on the internet for free (get a link for your phone)

1. Create a free GitHub account and a new **public** repository. Upload every file in this folder, including the `.streamlit` folder.
2. Go to **share.streamlit.io**, sign in with GitHub, and click **Create app**. Pick your repo, choose the `main` branch, set the file to `app.py`, then **Deploy**.
3. After 2–3 minutes you'll get a link like `yourname-finance-hub.streamlit.app`. Bookmark it on your phone.
   Free apps go to sleep after a few days without visitors. Opening the link wakes the app up in about 30 seconds.

## 3. Make it yours: everything is in `sources.py`

| To… | Do this in `sources.py` |
|---|---|
| Add a news site | Add `{"name": "...", "url": "<its RSS link>"}` to `NEWS_FEEDS` |
| Track a new topic | Add `{"name": "Google News", "url": gnews('your OR search when:1d'), "hint": "<section>"}` |
| Add a Substack permanently | Add its address + `/feed` to `READ_FEEDS` |
| Change how news is sorted | Edit the keyword lists in `CATEGORIES` |
| Add stocks to the board | NSE symbol + `.NS` (e.g. `TATAMOTORS.NS`), BSE + `.BO`, US as is (`AAPL`) |

The watchlist in the sidebar is saved in the page's address, so bookmarking the page keeps your watchlist.

## How it works (worth understanding before interviews)

- `news.py` downloads RSS feeds in parallel. It scores each headline against the keyword lists (3 points for a keyword in the title, 1 for one in the summary) and puts it in the top-scoring section. It then merges headlines that share at least 50% of their meaningful words (Jaccard similarity).
- `markets.py` pulls daily bars from Yahoo Finance through `yfinance`. The change shown is the latest price against the previous close. Volatility is the standard deviation of log returns × √252.
- `app.py` is the Streamlit interface. Market tiles are cached for 55 s and redrawn by a `st.fragment` timer. News is cached for 10 minutes and newsletters for 15.

## Good to know

- Quotes come free from Yahoo and **can lag a few minutes**, so this is for learning and tracking, not for placing trades. The open/closed markers ignore exchange holidays.
- A feed sometimes breaks when a site changes its RSS link. Check **Source health** in the sidebar to see which feed failed, then replace its URL in `sources.py`. The rest of the app keeps working.
- If Yahoo rate-limits you (you'll see a warning on the Markets tab), run `pip install -U yfinance`, or set the refresh to 2 minutes.
