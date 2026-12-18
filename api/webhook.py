# -*- coding: utf-8 -*-
from flask import Flask, request, jsonify
import requests
import datetime
import time
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)

BOT_TOKEN = "8613392574:AAF83_86w1TGHdYuZF5ZXjwQPJQD8ss7fCM"
VERSION = "v5-open-based"
YAHOO_HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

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

YAHOO_SPECIAL = {"BAJAJ-AUTO": "BAJAJ-AUTO.NS", "NAM-INDIA": "NAM-INDIA.NS", "360ONE": "360ONE.NS", "M&M": "M%26M.NS", "GVT&D": "GVT%26D.NS"}

SECTOR_LABELS = {
    "BANK": "🏦 Bank", "IT": "💻 IT", "AUTO": "🚗 Auto", "PHARMA": "💊 Pharma", "FMCG": "🛒 FMCG",
    "METAL": "⚙️ Metal", "REALTY": "🏢 Realty", "ENERGY": "⚡ Energy", "FINSERV": "💰 Fin Serv", "PSUBANK": "🏛️ PSU Bank"
}


def get_yahoo_symbol(symbol):
    return YAHOO_SPECIAL.get(symbol, f"{symbol}.NS")


def open_change(row):
    try:
        ltp = float(str(row.get("lastPrice", 0)).replace(",", ""))
        op = float(str(row.get("open", 0)).replace(",", ""))
    except Exception:
        return None
    if ltp > 0 and op > 0:
        return ltp, round((ltp - op) / op * 100, 2)
    return None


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
        quote = result[0].get("indicators", {}).get("quote", [{}])[0]
        closes = quote.get("close", [])
        opens = quote.get("open", [])
        if not timestamps or not closes or not opens:
            return None, None
        day_open = next((o for o in opens if o), None)
        if not day_open:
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
        change_pct = ((ltp - day_open) / day_open) * 100
        return round(ltp, 2), round(change_pct, 2)
    except Exception as e:
        print(f"Error {symbol}: {e}")
        return None, None


def yahoo_live_one(symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{get_yahoo_symbol(symbol)}"
        r = requests.get(url, params={"range": "1d", "interval": "1d"}, headers=YAHOO_HDRS, timeout=8)
        res = r.json()["chart"]["result"][0]
        ltp = res["meta"].get("regularMarketPrice")
        opens = res.get("indicators", {}).get("quote", [{}])[0].get("open", [])
        day_open = next((o for o in reversed(opens) if o), None)
        if ltp is None or not day_open:
            return None
        return symbol, (round(ltp, 2), round((ltp - day_open) / day_open * 100, 2))
    except Exception:
        return None


def fetch_live_yahoo():
    out = {}
    failed = list(FNO_SYMBOLS)
    for workers in (15, 5):
        if not failed:
            break
        with ThreadPoolExecutor(max_workers=workers) as ex:
            results = list(ex.map(yahoo_live_one, failed))
        for res in results:
            if res:
                out[res[0]] = res[1]
        failed = [s for s in failed if s not in out]
    return out


def fetch_live_map():
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=SECURITIES%20IN%20F%26O", headers=hdrs, timeout=6)
        rows = r.json().get("data", [])
        m = {}
        for s in rows:
            sym = s.get("symbol")
            if not sym or sym == "SECURITIES IN F&O":
                continue
            oc = open_change(s)
            if oc:
                m[sym] = oc
        if len(m) > 50:
            return m, "NSE live"
    except Exception as e:
        print(f"NSE failed: {e}")
    return fetch_live_yahoo(), "Yahoo (latest price)"


def get_cash_market_breadth():
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/allIndices", headers=hdrs, timeout=6)
        by_name = {row.get("index"): row for row in r.json().get("data", [])}
        for name in ("NIFTY TOTAL MARKET", "NIFTY 500"):
            row = by_name.get(name)
            if row and row.get("advances") is not None and row.get("declines") is not None:
                return {"index": name, "advances": int(row["advances"]),
                        "declines": int(row["declines"]), "unchanged": int(row.get("unchanged") or 0)}
    except Exception as e:
        print(f"Cash market failed: {e}")
    return None


def get_movers(symbols, date_obj=None, time_obj=None, live=False):
    all_stocks = []
    source = None
    if live:
        live_map, source = fetch_live_map()
        use_symbols = list(live_map.keys()) if symbols is FNO_SYMBOLS else symbols
        for symbol in use_symbols:
            if symbol in live_map:
                ltp, chg = live_map[symbol]
                all_stocks.append((symbol, ltp, chg))
    else:
        for symbol in symbols:
            ltp, chg = get_price_at_time_yahoo(symbol, date_obj, time_obj)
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
               "top_gainer": all_g[0] if all_g else None, "top_loser": all_l[0] if all_l else None,
               "source": source}
    if symbols is FNO_SYMBOLS:
        if live:
            cash = get_cash_market_breadth() if source == "NSE live" else None
            if cash:
                breadth["cash"] = cash
            else:
                breadth["cash_note"] = "unavailable right now"
        else:
            breadth["cash_note"] = "n/a for past dates"
    return gainers[:10], losers[:10], breadth


def get_nifty_change():
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050", headers=hdrs, timeout=6)
        for s in r.json().get("data", []):
            if s.get("symbol") == "NIFTY 50":
                oc = open_change(s)
                if oc:
                    return oc[1]
    except Exception:
        pass
    try:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5ENSEI",
                         params={"range": "1d", "interval": "1d"}, headers=YAHOO_HDRS, timeout=8)
        res = r.json()["chart"]["result"][0]
        ltp = res["meta"].get("regularMarketPrice")
        opens = res.get("indicators", {}).get("quote", [{}])[0].get("open", [])
        day_open = next((o for o in reversed(opens) if o), None)
        if ltp and day_open:
            return round((ltp - day_open) / day_open * 100, 2)
    except Exception:
        pass
    return None


def get_all_sectors_snapshot():
    live_map, source = fetch_live_map()
    if not live_map:
        return [], source
    results = []
    for sector, symbols in SECTOR_STOCKS.items():
        advances = declines = unchanged = count = 0
        total_change = 0
        for symbol in symbols:
            if symbol in live_map:
                chg = live_map[symbol][1]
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
    return results, source


def get_nifty50_data():
    session = requests.Session()
    hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
    try:
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050", headers=hdrs, timeout=6)
        stocks = r.json().get("data", [])
        all_stocks = []
        nifty_change = 0
        for s in stocks:
            symbol = s.get("symbol", "")
            oc = open_change(s)
            if oc is None:
                continue
            ltp, change_pct = oc
            if symbol == "NIFTY 50":
                nifty_change = change_pct
                continue
            all_stocks.append((symbol, ltp, change_pct))
        advances = sum(1 for _, _, c in all_stocks if c > 0)
        declines = sum(1 for _, _, c in all_stocks if c < 0)
        unchanged = len(all_stocks) - advances - declines
        all_g = sorted([s for s in all_stocks if s[2] > 0], key=lambda x: x[2], reverse=True)
        all_l = sorted([s for s in all_stocks if s[2] < 0], key=lambda x: x[2])
        gainers = sorted([s for s in all_stocks if 0 < s[2] < 3], key=lambda x: x[2], reverse=True)
        losers = sorted([s for s in all_stocks if -3 < s[2] < 0], key=lambda x: x[2])
        breadth = {"advances": advances, "declines": declines, "unchanged": unchanged,
                   "total": len(all_stocks), "nifty_change": nifty_change,
                   "top_gainer": all_g[0] if all_g else None, "top_loser": all_l[0] if all_l else None}
        return gainers[:5], losers[:5], breadth, all_g[:5], all_l[:5]
    except Exception as e:
        print(f"Nifty50 error: {e}")
        return [], [], {}, [], []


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


def build_sectors_snapshot(sectors_data, date_label, source=None):
    if not sectors_data:
        return "⚠️ Could not fetch sector data right now. Please try again in a minute."
    lines = ""
    for s in sectors_data:
        label = SECTOR_LABELS.get(s["sector"], s["sector"])
        avg = s["avg_change"]
        emoji = "🟢" if avg > 0 else "🔴"
        sign = "+" if avg > 0 else ""
        lines += f"{emoji} {label:<14}  A:{s['advances']}  D:{s['declines']}  {sign}{avg:.2f}%\n"
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *Sector Snapshot*\n📅 {date_label}\n_(% change from open)_\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{lines}\n_Tap /sector to drill into any sector_\n" + (f"_Data: {source}_\n" if source else "") + "━━━━━━━━━━━━━━━━━━━")


def build_message(gainers, losers, breadth, date_label, time_label=None, sector=None, nifty_change=None):
    time_str = f" at {time_label}" if time_label else ""
    sector_label = SECTOR_LABELS.get(sector, "All FnO") if sector else "All FnO"
    adv = breadth.get("advances", 0)
    dec = breadth.get("declines", 0)
    unc = breadth.get("unchanged", 0)
    total = breadth.get("total", 0)
    top_g = breadth.get("top_gainer")
    top_l = breadth.get("top_loser")
    verdict = get_verdict(adv, dec)
    nifty_line = ""
    if nifty_change is not None:
        sign = "+" if nifty_change > 0 else ""
        emoji = "🟢" if nifty_change > 0 else "🔴"
        nifty_line = f"{emoji} Nifty (from open): {sign}{nifty_change:.2f}%\n"
    top_g_line = f"🏆 Top Gainer: {top_g[0]} +{top_g[2]:.2f}%\n" if top_g else ""
    top_l_line = f"💀 Top Loser:  {top_l[0]} {top_l[2]:.2f}%\n" if top_l else ""
    cash = breadth.get("cash")
    cash_line = ""
    if cash:
        cash_line = (f"💵 *Cash market* ({cash['index'].title()}, vs prev close)\n"
                     f"📈 Advances: {cash['advances']}   📉 Declines: {cash['declines']}   ➡️ {cash['unchanged']} Unchanged\n")
    elif breadth.get("cash_note"):
        cash_line = f"💵 Cash market: {breadth['cash_note']}\n"
    breadth_section = (f"📊 *{sector_label} Breadth* ({total} stocks)\n{nifty_line}"
                       f"📈 Advances: {adv}   📉 Declines: {dec}   ➡️ {unc} Unchanged\n"
                       f"{cash_line}"
                       f"📊 Ratio: {adv}:{dec}\n{top_g_line}{top_l_line}🎯 Verdict: *{verdict}*")
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *{sector_label} — Top 10 Movers*\n"
            f"📅 {date_label}{time_str}\n_(0% to 3% move from open)_\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{breadth_section}\n\n━━━━━━━━━━━━━━━━━━━\n✅ *TOP 10 GAINERS* 📈\n"
            f"{make_table(gainers, True)}\n🔴 *TOP 10 LOSERS* 📉\n"
            f"{make_table(losers, False)}\n" + (f"_Data: {breadth.get('source')}_\n" if breadth.get("source") else "") + "━━━━━━━━━━━━━━━━━━━")


def build_nifty50_message(gainers, losers, breadth, top_g_all, top_l_all, date_label):
    if not breadth:
        return "⚠️ Could not fetch Nifty 50 data right now. Please try again in a minute."
    adv = breadth.get("advances", 0)
    dec = breadth.get("declines", 0)
    unc = breadth.get("unchanged", 0)
    nifty_change = breadth.get("nifty_change", 0)
    top_g = breadth.get("top_gainer")
    top_l = breadth.get("top_loser")
    verdict = get_verdict(adv, dec)
    sign = "+" if nifty_change > 0 else ""
    nifty_emoji = "🟢" if nifty_change > 0 else "🔴"
    top_g_line = f"🏆 Top Gainer: {top_g[0]} +{top_g[2]:.2f}%\n" if top_g else ""
    top_l_line = f"💀 Top Loser:  {top_l[0]} {top_l[2]:.2f}%\n" if top_l else ""
    return (f"━━━━━━━━━━━━━━━━━━━\n📊 *Nifty 50 Snapshot*\n📅 {date_label}\n_(% change from open)_\n━━━━━━━━━━━━━━━━━━━\n\n"
            f"{nifty_emoji} *Nifty 50: {sign}{nifty_change:.2f}%*\n"
            f"📈 Advances: {adv}   📉 Declines: {dec}   ➡️ {unc} Unchanged\n"
            f"📊 Ratio: {adv}:{dec}\n{top_g_line}{top_l_line}🎯 Verdict: *{verdict}*\n\n"
            f"━━━━━━━━━━━━━━━━━━━\n✅ *TOP 5 GAINERS (0-3%)* 📈\n{make_table(gainers, True)}\n"
            f"🔴 *TOP 5 LOSERS (0-3%)* 📉\n{make_table(losers, False)}\n"
            f"━━━━━━━━━━━━━━━━━━━\n🏆 *TOP 5 OVERALL GAINERS* 📈\n{make_table(top_g_all, True)}\n"
            f"💀 *TOP 5 OVERALL LOSERS* 📉\n{make_table(top_l_all, False)}\n━━━━━━━━━━━━━━━━━━━")


def parse_input(text):
    IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today = datetime.datetime.now(IST)
    parts = text.strip().split()
    if not parts:
        raise ValueError("Please give a date, e.g. 15-12-2026 9:40")

    date_str = parts[0].replace("/", "-").replace(".", "-")
    date_obj = None
    for fmt in ["%d-%m-%Y", "%d-%m-%y", "%d-%b-%Y", "%d-%b", "%Y-%m-%d"]:
        try:
            dt = datetime.datetime.strptime(date_str, fmt)
            if fmt == "%d-%b":
                dt = dt.replace(year=today.year)
            date_obj = dt
            break
        except Exception:
            continue
    if date_obj is None:
        raise ValueError("Could not read the date. Use like: 15-12-2026 9:40 am")

    time_obj = None
    if len(parts) >= 2:
        time_str = " ".join(parts[1:]).strip().upper().replace(".", "")
        for fmt in ["%H:%M", "%I:%M %p", "%I:%M%p", "%I %p", "%I%p"]:
            try:
                time_obj = datetime.datetime.strptime(time_str, fmt).time()
                break
            except Exception:
                continue
        if time_obj is None:
            raise ValueError("Could not read the time. Use like: 9:40 am or 14:30")
    return date_obj, time_obj


def send_msg(chat_id, text):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                  data={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})


def send_plain(chat_id, text):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                  data={"chat_id": chat_id, "text": text})


def run_debug():
    lines = [f"DEBUG  {VERSION}"]
    r = None
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/equity-stockIndices?index=SECURITIES%20IN%20F%26O", headers=hdrs, timeout=6)
        rows = r.json().get("data", [])
        with_open = sum(1 for x in rows if open_change(x))
        lines.append(f"NSE: HTTP {r.status_code}, {len(rows)} rows, {with_open} with open price")
    except Exception as e:
        code = r.status_code if r is not None else "none"
        lines.append(f"NSE: FAILED (HTTP {code}) {str(e)[:100]}")
    r = None
    try:
        session = requests.Session()
        hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Referer": "https://www.nseindia.com", "Accept": "application/json"}
        session.get("https://www.nseindia.com", headers=hdrs, timeout=6)
        r = session.get("https://www.nseindia.com/api/allIndices", headers=hdrs, timeout=6)
        by_name = {row.get("index"): row for row in r.json().get("data", [])}
        row = by_name.get("NIFTY TOTAL MARKET") or by_name.get("NIFTY 500")
        if row:
            lines.append(f"Cash mkt: {row.get('index')} adv {row.get('advances')} dec {row.get('declines')} unch {row.get('unchanged')}")
        else:
            lines.append(f"Cash mkt: HTTP {r.status_code}, indices found {len(by_name)}, no broad index")
    except Exception as e:
        code = r.status_code if r is not None else "none"
        lines.append(f"Cash mkt: FAILED (HTTP {code}) {str(e)[:100]}")
    r = None
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/RELIANCE.NS"
        r = requests.get(url, params={"range": "1d", "interval": "1d"}, headers=YAHOO_HDRS, timeout=8)
        res = r.json()["chart"]["result"][0]
        opens = res.get("indicators", {}).get("quote", [{}])[0].get("open", [])
        lines.append(f"Yahoo RELIANCE: HTTP {r.status_code}, price {res['meta'].get('regularMarketPrice')}, open {opens}")
    except Exception as e:
        code = r.status_code if r is not None else "none"
        lines.append(f"Yahoo RELIANCE: FAILED (HTTP {code}) {str(e)[:100]}")
    t0 = time.time()
    ym = fetch_live_yahoo()
    lines.append(f"Yahoo full fetch: {len(ym)}/{len(FNO_SYMBOLS)} stocks in {time.time() - t0:.1f}s")
    lines.append(f"Stocks in list: {len(FNO_SYMBOLS)}")
    return "\n".join(lines)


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

        elif text_lower == "/sectors":
            send_msg(chat_id, "⏳ Fetching all sectors snapshot...")
            today = datetime.datetime.now(IST).strftime("%d %b %Y")
            sectors_data, source = get_all_sectors_snapshot()
            send_msg(chat_id, build_sectors_snapshot(sectors_data, today, source))

        elif text_lower == "/debug":
            send_plain(chat_id, "Running diagnostics...")
            send_plain(chat_id, run_debug())

        elif text_lower == "/start":
            send_msg(chat_id,
                "👋 *FnO Alert Bot*\n\n*Commands:*\n"
                "📊 `/fno` - Today live top 10\n"
                "📅 `/fno 29-Apr 9:25` - Any date at time\n"
                "📊 `/nifty50` - Nifty 50 snapshot\n"
                "📈 `/sectors` - All sectors snapshot\n"
                "🛠 `/debug` - Check data sources\n"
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
            send_plain(chat_id, f"Error: {str(e)}")

    return jsonify({"ok": True})
