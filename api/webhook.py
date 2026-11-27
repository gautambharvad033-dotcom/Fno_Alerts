# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
import requests
import datetime
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

app = Flask(__name__)

BOT_TOKEN = "8613392574:AAF83_86w1TGHdYuZF5ZXjwQPJQD8ss7fCM"

SECTOR_STOCKS = {
    "BANK": ["HDFCBANK","ICICIBANK","SBIN","AXISBANK","KOTAKBANK","BANDHANBNK","FEDERALBNK","IDFCFIRSTB","INDUSINDBK","BANKBARODA","PNB","CANBK","UNIONBANK","INDIANB","RBLBANK","YESBANK","AUBANK","BANKINDIA"],
    "IT": ["TCS","INFY","HCLTECH","WIPRO","TECHM","MPHASIS","COFORGE","PERSISTENT","OFSS","KPITTECH"],
    "AUTO": ["MARUTI","BAJAJ-AUTO","TVSMOTOR","EICHERMOT","HEROMOTOCO","ASHOKLEY","MOTHERSON","BHARATFORG","BOSCHLTD","UNOMINDA","TIINDIA","HYUNDAI"],
    "PHARMA": ["SUNPHARMA","DRREDDY","CIPLA","LUPIN","AUROPHARMA","DIVISLAB","ALKEM","GLENMARK","LAURUSLABS","BIOCON","ZYDUSLIFE","MANKIND"],
    "FMCG": ["HINDUNILVR","ITC","NESTLEIND","BRITANNIA","DABUR","MARICO","COLPAL","GODREJCP","TATACONSUM","VBL","PATANJALI"],
    "METAL": ["TATASTEEL","JSWSTEEL","HINDALCO","VEDL","SAIL","NMDC","NATIONALUM","HINDZINC","COALINDIA","APLAPOLLO"],
    "REALTY": ["DLF","GODREJPROP","OBEROIRLTY","PHOENIXLTD","LODHA","PRESTIGE"],
    "ENERGY": ["RELIANCE","ONGC","BPCL","IOC","HINDPETRO","GAIL","OIL","PETRONET","ADANIGREEN","TATAPOWER","ADANIPOWER","NTPC","POWERGRID","NHPC","ADANIENSOL","WAAREEENER","INOXWIND","SOLARINDS","POWERINDIA"],
    "FINSERV": ["BAJFINANCE","BAJAJFINSV","HDFCLIFE","SBILIFE","ICICIGI","ICICILIFE","MUTHOOTFIN","CHOLAFIN","SHRIRAMFIN","MANAPPURAM","PNBHOUSING","LICHSGFIN","MFSL","HDFCAMC","ABCAPITAL","IRFC","RECLTD","PFC","IREDA","LTF","ANGELONE","MOTILALOFS","JIOFIN"],
    "PSUBANK": ["SBIN","BANKBARODA","PNB","CANBK","UNIONBANK","INDIANB","BANKINDIA","MAZDOCK","BDL","COCHINSHIP"]
}

FNO_SYMBOLS = [
    "360ONE", "ABB", "ABCAPITAL", "ADANIENSOL", "ADANIENT", "ADANIGREEN", "ADANIPORTS", "ADANIPOWER",
    "ALKEM", "AMBER", "AMBUJACEM", "ANANDRATHI", "ANGELONE", "APLAPOLLO", "APOLLOHOSP", "ASHOKLEY",
    "ASIANPAINT", "ASTRAL", "ATHERENERG", "AUBANK", "AUROPHARMA", "AXISBANK", "BAJAJ-AUTO", "BAJAJFINSV",
    "BAJFINANCE", "BANDHANBNK", "BANKBARODA", "BANKINDIA", "BDL", "BEL", "BHARATFORG", "BHARTIARTL",
    "BHEL", "BIOCON", "BLUESTARCO", "BOSCHLTD", "BPCL", "BRITANNIA", "BSE", "CAMS",
    "CANBK", "CDSL", "CGPOWER", "CHOLAFIN", "CIPLA", "COALINDIA", "COCHINSHIP", "COFORGE",
    "COLPAL", "CONCOR", "COROMANDEL", "CROMPTON", "CUB", "CUMMINSIND", "DABUR", "DATAPATTNS",
    "DELHIVERY", "DIVISLAB", "DIXON", "DLF", "DMART", "DRREDDY", "EICHERMOT", "ENRIN",
    "ETERNAL", "FEDERALBNK", "FORCEMOT", "FORTIS", "GAIL", "GLENMARK", "GMRAIRPORT", "GODFRYPHLP",
    "GODREJCP", "GODREJPROP", "GRASIM", "GVT&D", "HAL", "HAVELLS", "HCLTECH", "HDFCAMC",
    "HDFCBANK", "HDFCLIFE", "HEROMOTOCO", "HINDALCO", "HINDPETRO", "HINDUNILVR", "HINDZINC", "HYUNDAI",
    "ICICIBANK", "ICICIGI", "ICICILIFE", "IDEA", "IDFCFIRSTB", "IEX", "INDHOTEL", "INDIANB",
    "INDIGO", "INDUSINDBK", "INDUSTOWER", "INFY", "INOXWIND", "IOC", "IREDA", "IRFC",
    "ITC", "JINDALSTEL", "JIOFIN", "JSWENERGY", "JSWSTEEL", "JUBLFOOD", "KALYANKJIL", "KARURVYSYA",
    "KAYNES", "KEI", "KFINTECH", "KOTAKBANK", "KPITTECH", "LAURUSLABS", "LICHSGFIN", "LICI",
    "LODHA", "LT", "LTF", "LTM", "LUPIN", "M&M", "MAHABANK", "MANAPPURAM",
    "MANKIND", "MARICO", "MARUTI", "MAXHEALTH", "MAZDOCK", "MCX", "MFSL", "MOTHERSON",
    "MOTILALOFS", "MPHASIS", "MUTHOOTFIN", "NAM-INDIA", "NATIONALUM", "NAUKRI", "NAVINFLUOR", "NBCC",
    "NESTLEIND", "NHPC", "NMDC", "NTPC", "NYKAA", "OBEROIRLTY", "OFSS", "OIL",
    "ONGC", "PAGEIND", "PATANJALI", "PAYTM", "PERSISTENT", "PETRONET", "PFC", "PGEL",
    "PHOENIXLTD", "PIDILITIND", "PIIND", "PNB", "PNBHOUSING", "POLICYBZR", "POLYCAB", "POWERGRID",
    "POWERINDIA", "PREMIERENE", "PRESTIGE", "RADICO", "RBLBANK", "RECLTD", "RELIANCE", "RVNL",
    "SAGILITY", "SAIL", "SBICARD", "SBILIFE", "SBIN", "SHREECEM", "SHRIRAMFIN", "SIEMENS",
    "SOLARINDS", "SONACOMS", "SRF", "SUNPHARMA", "SUPREMEIND", "SUZLON", "SWIGGY", "SYRMA",
    "TATACONSUM", "TATAELXSI", "TATAPOWER", "TATASTEEL", "TCS", "TECHM", "TIINDIA", "TITAN",
    "TMPV", "TORNTPHARM", "TRENT", "TVSMOTOR", "UJJIVANSFB", "ULTRACEMCO", "UNIONBANK", "UNITDSPR",
    "UNOMINDA", "UPL", "VBL", "VEDL", "VMM", "VOLTAS", "WAAREEENER", "WIPRO",
    "YESBANK", "ZYDUSLIFE",
]

YAHOO_SPECIAL = {"BAJAJ-AUTO": "BAJAJ-AUTO.NS", "NAM-INDIA": "NAM-INDIA.NS", "360ONE": "360ONE.NS", "M&M": "M%26M.NS", "GVT&D": "GVT%26D.NS", "^NSEI": "%5ENSEI"}

SECTOR_LABELS = {
    "BANK": "🏦 Bank", "IT": "💻 IT", "AUTO": "🚗 Auto", "PHARMA": "💊 Pharma", "FMCG": "🛒 FMCG",
    "METAL": "⚙️ Metal", "REALTY": "🏢 Realty", "ENERGY": "⚡ Energy", "FINSERV": "💰 Fin Serv", "PSUBANK": "🏛️ PSU Bank"
}


def get_yahoo_symbol(symbol):
    return YAHOO_SPECIAL.get(symbol, f"{symbol}.NS")


def get_price_at_time_yahoo(symbol, date_obj, time_obj):
    try:
        yahoo_symbol = get_yahoo_symbol(symbol)
        date_ts = int(datetime.datetime(date_obj.year, date_obj.month, date_obj.day, 0, 0, 0).timestamp())
        end_ts = date_ts + 86400
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_symbol}"
        params = {"period1": date_ts, "period2": end_ts, "interval": "1m", "includePrePost": "false"}
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        r = requests.get(url, params=params, headers=hdrs, timeout=10)
        data = r.json()
        result = data.get("chart", {}).get("result", [])
        if not result:
            return None, None
        timestamps = result[0].get("timestamp", [])
        closes = result[0].get("indicators", {}).get("quote", [{}])[0].get("close", [])
        prev_close = result[0].get("meta", {}).get("chartPreviousClose", None)
        if not timestamps or not closes or prev_close is None:
            return None, None
        hour = time_obj.hour
        minute = time_obj.minute
        if hour == 9 and minute == 15:
            minute = 16
        target_seconds = hour * 3600 + minute * 60
        best_idx = None
        best_diff = float("inf")
        for i, ts in enumerate(timestamps):
            ist_dt = datetime.datetime.utcfromtimestamp(ts) + datetime.timedelta(hours=5, minutes=30)
            candle_seconds = ist_dt.hour * 3600 + ist_dt.minute * 60
            diff = abs(candle_seconds - target_seconds)
            if diff < best_diff and i < len(closes) and closes[i] is not None:
                best_diff = diff
                best_idx = i
        if best_idx is None:
            return None, None
        ltp = closes[best_idx]
        change_pct = ((ltp - prev_close) / prev_close) * 100
        return round(ltp, 2), round(change_pct, 2)
    except Exception as e:
        print(f"Error {symbol}: {e}")
        return None, None


def get_movers(symbols, date_obj=None, time_obj=None, live=False, workers=1):
    all_stocks = []
    if live:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=10)
        try:
            r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=SECURITIES%20IN%20F%26O", headers=hdrs, timeout=10)
            stock_map = {s.get("symbol"): s for s in r.json().get("data", [])}
            use_symbols = list(stock_map.keys()) if symbols is FNO_SYMBOLS else symbols
            for symbol in use_symbols:
                if symbol == "SECURITIES IN F&O":
                    continue
                if symbol in stock_map:
                    s = stock_map[symbol]
                    all_stocks.append((symbol, s.get("lastPrice", 0), s.get("pChange", 0)))
        except Exception as e:
            print(f"Live API error: {e}")
    else:
        symbols = list(symbols)
        if workers > 1:
            with ThreadPoolExecutor(max_workers=workers) as ex:
                prices = list(ex.map(lambda sym: get_price_at_time_yahoo(sym, date_obj, time_obj), symbols))
        else:
            prices = [get_price_at_time_yahoo(sym, date_obj, time_obj) for sym in symbols]
        for symbol, (ltp, chg) in zip(symbols, prices):
            if ltp is not None:
                all_stocks.append((symbol, ltp, chg))

    advances = sum(1 for _, _, c in all_stocks if c > 0)
    declines = sum(1 for _, _, c in all_stocks if c < 0)
    unchanged = len(all_stocks) - advances - declines
    all_g = sorted([s for s in all_stocks if s[2] > 0], key=lambda x: x[2], reverse=True)
    all_l = sorted([s for s in all_stocks if s[2] < 0], key=lambda x: x[2])
    gainers = sorted([s for s in all_stocks if 0 < s[2] < 3], key=lambda x: x[2], reverse=True)
    losers = sorted([s for s in all_stocks if -3 < s[2] < 0], key=lambda x: x[2])
    breadth = {"advances": advances, "declines": declines, "unchanged": unchanged, "total": len(all_stocks),
               "top_gainer": all_g[0] if all_g else None, "top_loser": all_l[0] if all_l else None}
    return gainers[:10], losers[:10], breadth


def get_nifty_change():
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=10)
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050", headers=hdrs, timeout=10)
        for s in r.json().get("data", []):
            if s.get("symbol") == "NIFTY 50":
                return s.get("pChange", 0)
    except Exception:
        pass
    return None


def get_all_sectors_snapshot():
    session = requests.Session()
    hdrs = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
    session.get("https://www.nseindia.com", headers=hdrs, timeout=10)
    try:
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=SECURITIES%20IN%20F%26O", headers=hdrs, timeout=10)
        stock_map = {s.get("symbol"): s for s in r.json().get("data", [])}
    except Exception:
        return []
    results = []
    for sector, symbols in SECTOR_STOCKS.items():
        advances = declines = unchanged = count = 0
        total_change = 0
        for symbol in symbols:
            if symbol in stock_map:
                chg = stock_map[symbol].get("pChange", 0)
                if chg > 0:
                    advances += 1
                elif chg < 0:
                    declines += 1
                else:
                    unchanged += 1
                total_change += chg
                count += 1
        avg = total_change / count if count > 0 else 0
        results.append({"sector": sector, "advances": advances, "declines": declines,
                        "unchanged": unchanged, "total": count, "avg_change": avg})
    results.sort(key=lambda x: x["avg_change"], reverse=True)
    return results


def fetch_nse_index(index_name, attempts=2, timeout=6):
    """Fetch an NSE index's constituents. Raises a clear error instead of returning silently empty data."""
    hdrs = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/market-data/live-equity-market",
    }
    # NSE needs spaces as %20 (not "+"), so build the query string by hand
    url = "https://www.nseindia.com/api/equity-stockIndices?index=" + quote(index_name, safe="")
    last_err = None
    for i in range(attempts):
        try:
            session = requests.Session()
            session.get("https://www.nseindia.com", headers=hdrs, timeout=timeout)
            session.get("https://www.nseindia.com/market-data/live-equity-market", headers=hdrs, timeout=timeout)
            r = session.get(url, headers=hdrs, timeout=timeout)
            if r.status_code != 200:
                raise Exception(f"HTTP {r.status_code}")
            data = r.json().get("data", [])
            if not data:
                raise Exception("NSE returned an empty data list")
            return data
        except Exception as e:
            last_err = e
            if i < attempts - 1:
                time.sleep(1)
    raise Exception(f"NSE fetch failed for {index_name}: {last_err}")


# Nifty 50 members (from your NSE csv, 50 symbols). Update this when the index changes.
NIFTY50_FALLBACK = {
    "ADANIENT", "ADANIPORTS", "APOLLOHOSP", "ASIANPAINT", "AXISBANK", "BSE", "BAJAJ-AUTO",
    "BAJFINANCE", "BAJAJFINSV", "BEL", "BHARTIARTL", "CIPLA", "COALINDIA", "DRREDDY", "EICHERMOT",
    "ETERNAL", "GRASIM", "HCLTECH", "HDFCBANK", "HDFCLIFE", "HINDALCO", "HINDUNILVR", "ICICIBANK",
    "ITC", "INFY", "INDIGO", "JSWSTEEL", "JIOFIN", "KOTAKBANK", "LT", "M&M", "MARUTI", "MAXHEALTH",
    "NTPC", "NESTLEIND", "ONGC", "POWERGRID", "RELIANCE", "SBILIFE", "SHRIRAMFIN", "SBIN",
    "SUNPHARMA", "TCS", "TATACONSUM", "TMPV", "TATASTEEL", "TECHM", "TITAN", "TRENT", "ULTRACEMCO",
}


YAHOO_NOTE = "Source: Yahoo Finance (NSE feed unavailable) - may lag a few minutes"


def fetch_yahoo_change(symbol):
    """(symbol, last price, % change vs previous session close) from Yahoo, or None."""
    try:
        path = "%5ENSEI" if symbol == "^NSEI" else get_yahoo_symbol(symbol)
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{path}",
                         params={"range": "5d", "interval": "1d"},
                         headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, timeout=6)
        res = r.json()["chart"]["result"][0]
        closes = [c for c in res["indicators"]["quote"][0].get("close", []) if c is not None]
        if len(closes) < 2:
            return None
        price = res["meta"].get("regularMarketPrice") or closes[-1]
        prev = closes[-2]
        return symbol, round(price, 2), round((price - prev) / prev * 100, 2)
    except Exception as e:
        print(f"Yahoo {symbol} failed: {e}")
        return None


def get_nifty50_rows():
    """Returns (stocks, nifty_change, note). stocks = [(symbol, ltp, pChange)].
    1) NSE's NIFTY 50 feed (one quick attempt). 2) If NSE refuses (404/403 from Vercel), Yahoo Finance
    for each stock in NIFTY50_FALLBACK, fetched in parallel."""
    nse_err = None
    try:
        stocks, nifty_change = [], None
        for s in fetch_nse_index("NIFTY 50", attempts=1, timeout=4):
            symbol = s.get("symbol", "")
            if symbol == "NIFTY 50":
                nifty_change = s.get("pChange", 0)
                continue
            stocks.append((symbol, s.get("lastPrice", 0), s.get("pChange", 0)))
        if stocks:
            nse_set = {x[0] for x in stocks}
            note = ""
            if nse_set != NIFTY50_FALLBACK:
                added = sorted(nse_set - NIFTY50_FALLBACK)
                removed = sorted(NIFTY50_FALLBACK - nse_set)
                note = f"Member list out of date - NSE adds: {', '.join(added) or '-'}; drop: {', '.join(removed) or '-'}"
            return stocks, nifty_change, note
    except Exception as e:
        nse_err = e
        print(f"Nifty 50 NSE feed failed: {e}")
    symbols = sorted(NIFTY50_FALLBACK) + ["^NSEI"]
    with ThreadPoolExecutor(max_workers=26) as ex:
        results = [r for r in ex.map(fetch_yahoo_change, symbols) if r]
    nifty_change = next((c for sym, _, c in results if sym == "^NSEI"), None)
    stocks = [r for r in results if r[0] != "^NSEI"]
    if len(stocks) < 30:
        raise Exception(f"NSE failed ({nse_err}) and Yahoo returned only {len(stocks)} stocks")
    return stocks, nifty_change, YAHOO_NOTE


def get_nifty50_data():
    stocks, nifty_change, note = get_nifty50_rows()
    all_stocks = stocks
    advances = sum(1 for _, _, c in all_stocks if c > 0)
    declines = sum(1 for _, _, c in all_stocks if c < 0)
    unchanged = len(all_stocks) - advances - declines
    all_g = sorted([s for s in all_stocks if s[2] > 0], key=lambda x: x[2], reverse=True)
    all_l = sorted([s for s in all_stocks if s[2] < 0], key=lambda x: x[2])
    gainers = sorted([s for s in all_stocks if 0 < s[2] < 3], key=lambda x: x[2], reverse=True)
    losers = sorted([s for s in all_stocks if -3 < s[2] < 0], key=lambda x: x[2])
    breadth = {"advances": advances, "declines": declines, "unchanged": unchanged,
               "total": len(all_stocks), "nifty_change": nifty_change, "note": note,
               "top_gainer": all_g[0] if all_g else None, "top_loser": all_l[0] if all_l else None}
    return gainers[:5], losers[:5], breadth, all_g[:5], all_l[:5]


def get_nifty50_movers():
    """Same shape as get_movers(): (gainers, losers, breadth, nifty_change)."""
    all_stocks, nifty_change, note = get_nifty50_rows()
    advances = sum(1 for _, _, c in all_stocks if c > 0)
    declines = sum(1 for _, _, c in all_stocks if c < 0)
    unchanged = len(all_stocks) - advances - declines
    all_g = sorted([s for s in all_stocks if s[2] > 0], key=lambda x: x[2], reverse=True)
    all_l = sorted([s for s in all_stocks if s[2] < 0], key=lambda x: x[2])
    gainers = sorted([s for s in all_stocks if 0 < s[2] < 3], key=lambda x: x[2], reverse=True)
    losers = sorted([s for s in all_stocks if -3 < s[2] < 0], key=lambda x: x[2])
    breadth = {"advances": advances, "declines": declines, "unchanged": unchanged, "total": len(all_stocks), "note": note,
               "top_gainer": all_g[0] if all_g else None, "top_loser": all_l[0] if all_l else None}
    return gainers[:10], losers[:10], breadth, nifty_change


def get_verdict(advances, declines):
    total = advances + declines
    if total == 0:
        return "No data"
    ratio = advances / total * 100
    if ratio >= 70:
        return "STRONGLY BULLISH 🟢"
    elif ratio >= 55:
        return "BULLISH 🟢"
    elif ratio >= 45:
        return "NEUTRAL ⚪"
    elif ratio >= 30:
        return "BEARISH 🔴"
    else:
        return "STRONGLY BEARISH 🔴"


def make_table(stocks, is_gainer):
    lines = "`#   SYMBOL         LTP        CHG%`\n`────────────────────────────────`\n"
    for i, (s, l, c) in enumerate(stocks, 1):
        sign = "+" if is_gainer else ""
        lines += f"`{str(i).ljust(2)}  {s[:12].ljust(12)}  {'Rs' + str(l):<10}  {sign}{c:.2f}%`\n"
    return lines if stocks else "`  None`\n"


def build_sectors_snapshot(sectors_data, date_label):
    lines = ""
    for s in sectors_data:
        label = SECTOR_LABELS.get(s["sector"], s["sector"])
        avg = s["avg_change"]
        emoji = "🟢" if avg > 0 else "🔴"
        sign = "+" if avg > 0 else ""
        lines += f"{emoji} {label:<14}  A:{s['advances']}  D:{s['declines']}  {sign}{avg:.2f}%\n"
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *Sector Snapshot*\n📅 {date_label}\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{lines}\n_Tap /sector to drill into any sector_\n━━━━━━━━━━━━━━━━━━━")


def build_message(gainers, losers, breadth, date_label, time_label=None, sector=None, nifty_change=None, title=None):
    time_str = f" at {time_label}" if time_label else ""
    sector_label = title or (SECTOR_LABELS.get(sector, "All FnO") if sector else "All FnO")
    adv = breadth.get("advances", 0)
    dec = breadth.get("declines", 0)
    unc = breadth.get("unchanged", 0)
    total = breadth.get("total", 0)
    top_g = breadth.get("top_gainer")
    top_l = breadth.get("top_loser")
    verdict = get_verdict(adv, dec)
    note = breadth.get("note", "")
    note_line = f"_{note}_\n" if note else ""
    nifty_line = ""
    if nifty_change is not None:
        sign = "+" if nifty_change > 0 else ""
        emoji = "🟢" if nifty_change > 0 else "🔴"
        nifty_line = f"{emoji} Nifty: {sign}{nifty_change:.2f}%\n"
    top_g_line = f"🏆 Top Gainer: {top_g[0]} +{top_g[2]:.2f}%\n" if top_g else ""
    top_l_line = f"💀 Top Loser:  {top_l[0]} {top_l[2]:.2f}%\n" if top_l else ""
    breadth_section = (f"📊 *{sector_label} Breadth* ({total} stocks)\n{nifty_line}"
                       f"📈 Advances: {adv}   📉 Declines: {dec}   ➡️ {unc} Unchanged\n"
                       f"📊 Ratio: {adv}:{dec}\n{top_g_line}{top_l_line}🎯 Verdict: *{verdict}*")
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *{sector_label} — Top 10 Movers*\n"
            f"📅 {date_label}{time_str}\n_(0% to 3% move only)_\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{breadth_section}\n\n━━━━━━━━━━━━━━━━━━━\n✅ *TOP 10 GAINERS* 📈\n"
            f"{make_table(gainers, True)}\n🔴 *TOP 10 LOSERS* 📉\n"
            f"{make_table(losers, False)}\n{note_line}━━━━━━━━━━━━━━━━━━━")


def build_nifty50_message(gainers, losers, breadth, top_g_all, top_l_all, date_label):
    adv = breadth.get("advances", 0)
    dec = breadth.get("declines", 0)
    unc = breadth.get("unchanged", 0)
    nifty_change = breadth.get("nifty_change")
    top_g = breadth.get("top_gainer")
    top_l = breadth.get("top_loser")
    verdict = get_verdict(adv, dec)
    note = breadth.get("note", "")
    note_line = f"_{note}_\n" if note else ""
    if nifty_change is None:
        nifty_text, nifty_emoji = "n/a", "⚪"
    else:
        nifty_text = f"{'+' if nifty_change > 0 else ''}{nifty_change:.2f}%"
        nifty_emoji = "🟢" if nifty_change > 0 else "🔴"
    top_g_line = f"🏆 Top Gainer: {top_g[0]} +{top_g[2]:.2f}%\n" if top_g else ""
    top_l_line = f"💀 Top Loser:  {top_l[0]} {top_l[2]:.2f}%\n" if top_l else ""
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *Nifty 50 Snapshot*\n📅 {date_label}\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{nifty_emoji} *Nifty 50: {nifty_text}*\n"
            f"📈 Advances: {adv}   📉 Declines: {dec}   ➡️ {unc} Unchanged\n"
            f"📊 Ratio: {adv}:{dec}\n{top_g_line}{top_l_line}🎯 Verdict: *{verdict}*\n\n"
            f"━━━━━━━━━━━━━━━━━━━\n✅ *TOP 5 GAINERS (0-3%)* 📈\n{make_table(gainers, True)}\n"
            f"🔴 *TOP 5 LOSERS (0-3%)* 📉\n{make_table(losers, False)}\n"
            f"━━━━━━━━━━━━━━━━━━━\n🏆 *TOP 5 OVERALL GAINERS* 📈\n{make_table(top_g_all, True)}\n"
            f"💀 *TOP 5 OVERALL LOSERS* 📉\n{make_table(top_l_all, False)}\n{note_line}━━━━━━━━━━━━━━━━━━━")


def parse_input(text):
    """Parse '<date> [<time>]'. Raises ValueError for anything it can't read instead of silently using today."""
    IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today = datetime.datetime.now(IST)
    parts = text.strip().split()
    if not parts:
        return today, None
    date_obj = None
    date_formats = ["%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%d-%m-%y", "%d/%m/%y",
                    "%d-%b-%Y", "%d-%b-%y", "%d-%b", "%d/%m", "%d-%m", "%Y-%m-%d", "%Y/%m/%d"]
    for fmt in date_formats:
        try:
            dt = datetime.datetime.strptime(parts[0], fmt)
        except ValueError:
            continue
        if "%Y" not in fmt and "%y" not in fmt:
            dt = dt.replace(year=today.year)
        date_obj = dt
        break
    if date_obj is None:
        raise ValueError(f"Couldn't read the date '{parts[0]}'. Use e.g. 25-11-2026, 25/11/2026 or 25-Nov")
    if date_obj.date() > today.date():
        raise ValueError(f"{date_obj.strftime('%d %b %Y')} is in the future")
    time_obj = None
    if len(parts) >= 2:
        time_text = "".join(parts[1:]).upper()
        for fmt in ["%H:%M", "%I:%M%p", "%I%p"]:
            try:
                time_obj = datetime.datetime.strptime(time_text, fmt).time()
                break
            except ValueError:
                continue
        if time_obj is None:
            raise ValueError(f"Couldn't read the time '{' '.join(parts[1:])}'. Use e.g. 9:45, 9:45 am or 14:30")
    return date_obj, time_obj


def send_msg(chat_id, text):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                  data={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})


def send_buttons(chat_id, text, buttons):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                  json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown",
                        "reply_markup": {"inline_keyboard": buttons}})


def sector_menu(chat_id):
    buttons = [
        [{"text": "🏦 Bank", "callback_data": "sector_BANK"},
         {"text": "💻 IT", "callback_data": "sector_IT"},
         {"text": "🚗 Auto", "callback_data": "sector_AUTO"}],
        [{"text": "💊 Pharma", "callback_data": "sector_PHARMA"},
         {"text": "🛒 FMCG", "callback_data": "sector_FMCG"},
         {"text": "⚙️ Metal", "callback_data": "sector_METAL"}],
        [{"text": "🏢 Realty", "callback_data": "sector_REALTY"},
         {"text": "⚡ Energy", "callback_data": "sector_ENERGY"},
         {"text": "💰 Fin Serv", "callback_data": "sector_FINSERV"}],
        [{"text": "🏛️ PSU Bank", "callback_data": "sector_PSUBANK"},
         {"text": "📊 All FnO", "callback_data": "sector_ALL"}]
    ]
    send_buttons(chat_id, "🏷️ *Select a Sector:*\nTap any sector to get live top gainers and losers!", buttons)


def answer_callback(callback_id):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery",
                  json={"callback_query_id": callback_id})


@app.route("/api/webhook", methods=["GET"])
def home():
    return "FnO Bot is running! ✅", 200


@app.route("/api/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}
    chat_id = None
    try:
        IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

        if "callback_query" in update:
            callback = update["callback_query"]
            chat_id = callback["message"]["chat"]["id"]
            data = callback.get("data", "")
            answer_callback(callback["id"])
            if data.startswith("sector_"):
                sector = data.replace("sector_", "")
                today = datetime.datetime.now(IST).strftime("%d %b %Y")
                symbols = FNO_SYMBOLS if sector == "ALL" else SECTOR_STOCKS.get(sector, [])
                label = "All FnO" if sector == "ALL" else SECTOR_LABELS.get(sector, sector)
                send_msg(chat_id, f"⏳ Fetching {label} data...")
                gainers, losers, breadth = get_movers(symbols, live=True)
                send_msg(chat_id, build_message(gainers, losers, breadth, date_label=today,
                         sector=None if sector == "ALL" else sector, nifty_change=get_nifty_change()))
            return jsonify({"ok": True})

        msg = update.get("message", {})
        full_text = msg.get("text", "").strip()
        text_lower = full_text.lower()
        chat_id = msg.get("chat", {}).get("id")
        if not chat_id:
            return jsonify({"ok": True})

        if text_lower == "/nifty50":
            send_msg(chat_id, "⏳ Fetching Nifty 50 data...")
            today = datetime.datetime.now(IST).strftime("%d %b %Y")
            gainers, losers, breadth, top_g_all, top_l_all = get_nifty50_data()
            send_msg(chat_id, build_nifty50_message(gainers, losers, breadth, top_g_all, top_l_all, today))

        elif text_lower.startswith("/niftymovers"):
            parts = full_text.split(maxsplit=1)
            args = parts[1].strip() if len(parts) > 1 else ""
            if not args:
                send_msg(chat_id, "⏳ Fetching live Nifty 50 movers...")
                today = datetime.datetime.now(IST).strftime("%d %b %Y")
                gainers, losers, breadth, nifty_change = get_nifty50_movers()
                send_msg(chat_id, build_message(gainers, losers, breadth, date_label=today,
                         nifty_change=nifty_change, title="Nifty 50"))
            else:
                date_obj, time_obj = parse_input(args)
                date_label = date_obj.strftime("%d %b %Y")
                time_obj = time_obj or datetime.time(15, 30)
                time_label = time_obj.strftime("%I:%M %p")
                send_msg(chat_id, f"⏳ Fetching Nifty 50 for *{date_label}* at *{time_label}*...")
                gainers, losers, breadth = get_movers(sorted(NIFTY50_FALLBACK), date_obj=date_obj,
                                                      time_obj=time_obj, workers=20)
                if breadth["total"] == 0:
                    send_msg(chat_id, f"No data for {date_label} at {time_label}. Market may have been closed, "
                                      f"or the date is too old for 1-minute data.")
                else:
                    _, nifty_chg = get_price_at_time_yahoo("^NSEI", date_obj, time_obj)
                    send_msg(chat_id, build_message(gainers, losers, breadth, date_label=date_label,
                             time_label=time_label, nifty_change=nifty_chg, title="Nifty 50"))

        elif text_lower == "/sectors":
            send_msg(chat_id, "⏳ Fetching all sectors snapshot...")
            today = datetime.datetime.now(IST).strftime("%d %b %Y")
            send_msg(chat_id, build_sectors_snapshot(get_all_sectors_snapshot(), today))

        elif text_lower == "/start":
            send_msg(chat_id,
                "👋 *FnO Alert Bot*\n\n*Commands:*\n"
                "📊 `/fno` - Today live top 10\n"
                "📅 `/fno 29-Apr 9:25` - Any date at time\n"
                "📊 `/nifty50` - Nifty 50 snapshot\n"
                "📊 `/niftymovers` - Nifty 50 live top 10\n"
                "📅 `/niftymovers 29-Apr 9:25` - Nifty 50 on any date at time\n"
                "📈 `/sectors` - All sectors snapshot\n"
                "🏷️ `/sector` - Browse by sector\n"
                "🏷️ `/sector bank 29-Apr 9:25` - Sector on any date\n\n"
                "⏰ Auto alert every weekday at 9:25 AM IST\n"
                "_Note: Use 9:16 for first candle data_"
            )

        elif text_lower.startswith("/sector"):
            parts = full_text.split(maxsplit=1)
            args = parts[1].strip() if len(parts) > 1 else ""
            if not args:
                sector_menu(chat_id)
            else:
                arg_parts = args.split(maxsplit=1)
                sector_key = arg_parts[0].upper()
                rest = arg_parts[1] if len(arg_parts) > 1 else ""
                if sector_key not in SECTOR_STOCKS:
                    send_msg(chat_id, "Invalid sector! Use: BANK, IT, AUTO, PHARMA, FMCG, METAL, REALTY, ENERGY, FINSERV, PSUBANK")
                    return jsonify({"ok": True})
                symbols = SECTOR_STOCKS[sector_key]
                label = SECTOR_LABELS.get(sector_key, sector_key)
                if not rest:
                    today = datetime.datetime.now(IST).strftime("%d %b %Y")
                    send_msg(chat_id, f"⏳ Fetching {label} live data...")
                    gainers, losers, breadth = get_movers(symbols, live=True)
                    send_msg(chat_id, build_message(gainers, losers, breadth, date_label=today,
                             sector=sector_key, nifty_change=get_nifty_change()))
                else:
                    date_obj, time_obj = parse_input(rest)
                    date_label = date_obj.strftime("%d %b %Y")
                    time_obj = time_obj or datetime.time(15, 30)
                    time_label = time_obj.strftime("%I:%M %p")
                    send_msg(chat_id, f"⏳ Fetching {label} for *{date_label}* at *{time_label}*...")
                    gainers, losers, breadth = get_movers(symbols, date_obj=date_obj, time_obj=time_obj)
                    send_msg(chat_id, build_message(gainers, losers, breadth, date_label=date_label,
                             time_label=time_label, sector=sector_key))

        elif text_lower.startswith("/fno"):
            parts = full_text.split(maxsplit=1)
            args = parts[1].strip() if len(parts) > 1 else ""
            if not args:
                send_msg(chat_id, "⏳ Fetching live FnO data...")
                gainers, losers, breadth = get_movers(FNO_SYMBOLS, live=True)
                today = datetime.datetime.now(IST).strftime("%d %b %Y")
                send_msg(chat_id, build_message(gainers, losers, breadth, date_label=today,
                         nifty_change=get_nifty_change()))
            else:
                date_obj, time_obj = parse_input(args)
                date_label = date_obj.strftime("%d %b %Y")
                time_obj = time_obj or datetime.time(15, 30)
                time_label = time_obj.strftime("%I:%M %p")
                send_msg(chat_id, f"⏳ Fetching *{date_label}* at *{time_label}*...\n_May take 2-3 mins_")
                gainers, losers, breadth = get_movers(FNO_SYMBOLS, date_obj=date_obj, time_obj=time_obj)
                send_msg(chat_id, build_message(gainers, losers, breadth, date_label=date_label,
                         time_label=time_label))

    except Exception as e:
        print(f"Error: {e}")
        if chat_id:
            send_msg(chat_id, f"Error: {str(e)}")

    return jsonify({"ok": True})
