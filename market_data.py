"""Calcolo delle metriche oggettive: solo matematica, nessuna AI."""
import time

def _pct(a, b): return (a / b - 1) * 100

def _rsi(close, n=14):
    d = close.diff()
    up, dn = d.clip(lower=0), -d.clip(upper=0)
    au, ad = up.ewm(alpha=1 / n, adjust=False).mean(), dn.ewm(alpha=1 / n, adjust=False).mean()
    if ad.iloc[-1] == 0: return 100.0
    return float(100 - 100 / (1 + au.iloc[-1] / ad.iloc[-1]))

def metrics_from_df(df):
    df = df.dropna(subset=["Close"])
    if len(df) < 60: raise ValueError("dati storici insufficienti (meno di 60 sedute)")
    c, h, v = df["Close"], df["High"], df["Volume"].fillna(0)
    last = float(c.iloc[-1])
    sma50 = float(c.tail(50).mean())
    sma200 = float(c.tail(200).mean()) if len(c) >= 200 else None
    high52 = float(h.tail(252).max())
    rsi = _rsi(c)
    vol = None
    base, week = float(v.iloc[-25:-5].mean()), float(v.tail(5).mean())
    if len(v) >= 25 and base > 0 and week > 0: vol = _pct(week, base)
    if sma200 is None: regime = "Dati insufficienti"
    elif last > sma50 > sma200: regime = "Forza"
    elif last < sma200: regime = "Debolezza"
    else: regime = "Neutro"
    return {
        "prezzo": round(last, 2), "data_prezzo": df.index[-1].strftime("%d/%m/%Y"),
        "var_sett": round(_pct(last, float(c.iloc[-6])), 2), "var_mese": round(_pct(last, float(c.iloc[-22])), 2),
        "max52": round(high52, 2), "dist_max52": round(_pct(last, high52), 2),
        "sma50": round(sma50, 2), "sma200": round(sma200, 2) if sma200 else None,
        "sopra_sma50": last > sma50, "sopra_sma200": (last > sma200) if sma200 else None, "regime": regime,
        "rsi": round(rsi, 1), "rsi_stato": "ipercomprato" if rsi > 70 else "ipervenduto" if rsi < 30 else "neutro",
        "vol_vs_media20": round(vol, 1) if vol is not None else None,
        "vol_stato": None if vol is None else "elevati" if vol >= 50 else "ridotti" if vol <= -40 else "nella norma",
    }

def _news(t, n=5):
    try: items = t.news or []
    except Exception: items = []
    out = []
    for it in items:
        c = it.get("content") or it
        url = (c.get("canonicalUrl") or {}).get("url") or (c.get("clickThroughUrl") or {}).get("url") or it.get("link") or c.get("link")
        if c.get("title") and url:
            out.append({"titolo": c["title"], "url": url, "fonte": (c.get("provider") or {}).get("displayName") or it.get("publisher") or "",
                        "data": str(c.get("pubDate") or c.get("displayTime") or "")[:10]})
        if len(out) >= n: break
    return out

def analyze(ticker, nome=""):
    import yfinance as yf
    t = yf.Ticker(ticker)
    m = metrics_from_df(t.history(period="1y"))
    try: m["valuta"] = t.fast_info["currency"]
    except Exception: m["valuta"] = ""
    m.update(ticker=ticker, nome=nome or ticker, notizie=_news(t))
    time.sleep(1)
    return m
