import json, re, sys
from datetime import datetime
import ai_analyst, market_data, notifier

def num(x):
    return float(str(x).replace("%", "").replace(",", ".").strip())

def load_watchlist():
    wl = json.load(open("watchlist.json", encoding="utf-8"))
    default, items = num(wl.get("soglia_drawdown_default_pct", -10)), []
    for t in wl["titoli"]:
        t = {"ticker": t} if isinstance(t, str) else t
        tk = str(t["ticker"]).strip().upper()
        if not re.fullmatch(r"[A-Z0-9.\-=^]{1,15}", tk): print(f"Ticker ignorato (formato non valido): {tk}"); continue
        items.append({"ticker": tk, "nome": t.get("nome") or tk, "soglia": -abs(num(t.get("soglia_drawdown_pct", default)))})
    return items, abs(num(wl.get("soglia_movimento_settimanale_pct", 7)))

def main():
    if "--test-email" in sys.argv:
        notifier.send("AI Market Radar: email di test", "<p>Le notifiche funzionano.</p>", "Le notifiche funzionano.")
        print("Email di test inviata"); return
    items, wk_thr = load_watchlist()
    rows, errors = [], []
    for it in items:
        try:
            m = market_data.analyze(it["ticker"], it["nome"]); m["soglia"] = it["soglia"]; rows.append(m)
            print(f"ok {it['ticker']}")
        except Exception as ex:
            errors.append(it["ticker"]); print(f"ERRORE {it['ticker']}: {str(ex)[:150]}")
    date = datetime.now().strftime("%d/%m/%Y")
    if not rows:
        notifier.send("AI Market Radar: report non generato", "<p>Nessun dato scaricato da Yahoo Finance. Riprova più tardi dalla scheda Actions.</p>", "Nessun dato scaricato.")
        sys.exit(1)
    ai, ai_error = ai_analyst.commentary(rows)
    if ai_error: print(ai_error)
    alerts = []
    for m in rows:
        m["commento_auto"] = ai_analyst.fallback(m)
        if m["dist_max52"] <= m["soglia"]:
            alerts.append(f'{m["ticker"]}: ritracciamento del {m["dist_max52"]:+.1f}% dai massimi a 52 settimane (soglia {m["soglia"]:+.0f}%)')
        if abs(m["var_sett"]) >= wk_thr:
            alerts.append(f'{m["ticker"]}: movimento settimanale di {m["var_sett"]:+.1f}% (soglia ±{wk_thr:g}%)')
    html, text = notifier.build(rows, errors, alerts, ai, ai_error, date)
    notifier.send(f'AI Market Radar: report del {date}' + (" ⚠ avvisi" if alerts else ""), html, text)
    print(f"Report inviato ({len(rows)} titoli, {len(alerts)} avvisi)")

main()
