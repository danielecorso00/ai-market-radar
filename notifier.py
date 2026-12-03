import os, smtplib, ssl
from email.message import EmailMessage
from html import escape as e

BADGE = {"Forza": ("#e3f4ea", "#1a7f4b"), "Neutro": ("#fff4d6", "#8a6d00"), "Debolezza": ("#fde7e5", "#b3261e")}
GRAY = ("#eceff1", "#546e7a")
DISCLAIMER = ("Report generato automaticamente a scopo informativo con dati Yahoo Finance (non ufficiali, possibili ritardi o errori). "
              "Non costituisce consulenza finanziaria né invito a compiere operazioni. Le performance passate non garantiscono quelle future.")

def send(subject, html, text):
    user, pw, to = os.environ.get("SMTP_USER", ""), os.environ.get("SMTP_PASS", ""), os.environ.get("EMAIL_TO", "")
    if not (user and pw and to): raise RuntimeError("Mancano i secret SMTP_USER, SMTP_PASS o EMAIL_TO")
    m = EmailMessage(); m["Subject"], m["From"], m["To"] = subject, user, to
    m.set_content(text); m.add_alternative(html, subtype="html")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=30) as s:
        s.login(user, pw.replace(" ", "")); s.send_message(m)

def _pct(x, bold=False):
    col = "#1a7f4b" if x > 0 else "#b3261e" if x < 0 else "#555"
    return f'<span style="color:{col}">{x:+.1f}%</span>'

def _badge(regime):
    bg, fg = BADGE.get(regime, GRAY)
    return f'<span style="background:{bg};color:{fg};padding:2px 8px;border-radius:10px;font-size:12px;font-weight:bold">{e(regime)}</span>'

def build(rows, errors, alerts, ai, ai_error, date):
    td = 'style="padding:6px 8px;border-bottom:1px solid #e0e6ec;text-align:right"'
    tl = 'style="padding:6px 8px;border-bottom:1px solid #e0e6ec;text-align:left"'
    th = 'style="padding:6px 8px;background:#f1f5f9;text-align:right;font-size:12px"'
    h = [f'<div style="font-family:Arial,sans-serif;max-width:720px;margin:auto;color:#1c2733"><h2 style="margin-bottom:2px">AI Market Radar</h2><div style="color:#666">Report settimanale al {e(date)}</div>']
    if alerts:
        h.append('<div style="background:#fff3cd;border:1px solid #e0b400;border-radius:8px;padding:10px 14px;margin:14px 0"><b>&#9888; Avvisi</b><ul style="margin:6px 0 0 18px;padding:0">'
                 + "".join(f"<li>{e(a)}</li>" for a in alerts) + "</ul></div>")
    h.append(f'<table style="border-collapse:collapse;width:100%;font-size:14px;margin:14px 0"><tr><th {th.replace("right","left")}>Titolo</th><th {th}>Prezzo</th><th {th}>Sett.</th><th {th}>Da max 52s</th><th {th}>RSI 14g</th><th {th}>Trend</th></tr>')
    for m in rows:
        h.append(f'<tr><td {tl}><b>{e(m["ticker"])}</b></td><td {td}>{m["prezzo"]:,.2f} {e(m["valuta"])}</td><td {td}>{_pct(m["var_sett"])}</td>'
                 f'<td {td}>{_pct(m["dist_max52"])}</td><td {td}>{m["rsi"]:.0f}</td><td {td}>{_badge(m["regime"])}</td></tr>')
    h.append("</table>")
    for m in rows:
        a = ai.get(m["ticker"])
        sma = f'SMA 50: {m["sma50"]:,.2f} · SMA 200: {m["sma200"]:,.2f}' if m["sma200"] else f'SMA 50: {m["sma50"]:,.2f} · SMA 200: n.d.'
        vol = "" if m["vol_vs_media20"] is None else f' · Volumi settimana vs media 20g: {m["vol_vs_media20"]:+.0f}% ({e(m["vol_stato"])})'
        news = "".join(f'<li><a href="{e(n["url"])}" style="color:#0b5cad">{e(n["titolo"])}</a> <span style="color:#777;font-size:12px">{e(n["fonte"])} {e(n["data"])}</span></li>'
                       for n in m["notizie"] if n["url"].startswith(("http://", "https://")))
        h.append(f'<div style="border:1px solid #d8dee6;border-radius:8px;padding:12px 14px;margin:12px 0">'
                 f'<div style="font-size:16px"><b>{e(m["nome"])}</b> <span style="color:#666">({e(m["ticker"])})</span> {_badge(m["regime"])}</div>'
                 f'<div style="font-size:13px;color:#444;margin:6px 0">Mese: {_pct(m["var_mese"])} · Max 52s: {m["max52"]:,.2f} · {sma} · RSI {m["rsi"]:.0f} ({e(m["rsi_stato"])}){vol}</div>'
                 f'<p style="margin:8px 0">{e(a["commento"] if a else m["commento_auto"])}</p>'
                 + (f'<p style="margin:8px 0;color:#444"><i>Notizie:</i> {e(a["driver"])}</p>' if a else "")
                 + (f'<ul style="margin:6px 0 0 18px;padding:0;font-size:13px">{news}</ul>' if news else '<div style="font-size:13px;color:#777">Nessuna notizia disponibile.</div>') + "</div>")
    if errors: h.append('<p style="color:#b3261e;font-size:13px">Dati non disponibili per: ' + e(", ".join(errors)) + "</p>")
    if ai_error: h.append(f'<p style="color:#8a6d00;font-size:13px">{e(ai_error)}</p>')
    h.append(f'<p style="color:#777;font-size:12px;margin-top:20px">{e(DISCLAIMER)}</p></div>')
    text = [f"AI Market Radar - report al {date}", ""] + [f"! {a}" for a in alerts] + [""]
    for m in rows:
        a = ai.get(m["ticker"])
        text += [f'{m["ticker"]}: {m["prezzo"]:,.2f} {m["valuta"]} | sett {m["var_sett"]:+.1f}% | da max52 {m["dist_max52"]:+.1f}% | RSI {m["rsi"]:.0f} | {m["regime"]}',
                 a["commento"] if a else m["commento_auto"], ""]
    return "".join(h), "\n".join(text + [DISCLAIMER])
