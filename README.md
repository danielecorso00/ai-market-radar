# AI Market Radar

Report settimanale automatico sulla mia watchlist di azioni ed ETF, generato in cloud con GitHub Actions e inviato via email.

> **English summary:** a personal, serverless automation that every Friday evening downloads 12 months of price data for a watchlist, computes objective indicators in Python (weekly/monthly change, drawdown from 52-week high, SMA 50/200 trend regime, RSI 14, volume anomaly), asks Google Gemini to describe the numbers in plain language (no advice, no predictions), and emails an HTML report. Built as a learning project in process automation.

## Disclaimer

Progetto personale a scopo **informativo e didattico**. Non costituisce consulenza finanziaria, raccomandazione di investimento o invito a compiere operazioni. I dati provengono da Yahoo Finance tramite la libreria non ufficiale `yfinance` e possono contenere ritardi o errori. Le performance passate non sono indicative di quelle future.

## Cosa fa

1. Ogni venerdì alle 22:30 UTC (dopo la chiusura di Wall Street) GitHub Actions avvia lo script.
2. `market_data.py` scarica 12 mesi di dati per ogni ticker di `watchlist.json` e calcola metriche **solo con matematica in Python** (nessuna AI nei calcoli).
3. `ai_analyst.py` passa a Gemini i numeri già calcolati e i titoli delle notizie: l'AI li *descrive*, non li calcola. Un filtro scarta ogni testo con linguaggio da consiglio ("compra", "vendi"...) e lo sostituisce con un commento generato da regole.
4. `notifier.py` costruisce l'email HTML (tabella riepilogativa, schede per titolo, avvisi) e la invia via SMTP Gmail.

```
watchlist.json ──> market_data.py (yfinance + metriche) ──> ai_analyst.py (Gemini)
                                                                  │
                                         notifier.py (email HTML) <┘   ← GitHub Actions, ogni venerdì
```

## Metriche calcolate

| Metrica | Definizione |
|---|---|
| Var. settimanale / mensile | Chiusura attuale vs chiusura di 5 / 21 sedute fa |
| Distanza dal massimo a 52 sett. | Chiusura attuale vs massimo (High) delle ultime 252 sedute |
| Regime di trend | **Forza**: prezzo > SMA 50 > SMA 200. **Debolezza**: prezzo < SMA 200. Altrimenti **Neutro** |
| RSI 14g | Indice di forza relativa di Wilder; >70 ipercomprato, <30 ipervenduto |
| Anomalia volumi | Volume medio ultime 5 sedute vs media delle 20 precedenti |

Avviso automatico in testa all'email se un titolo supera la soglia di ritracciamento impostata in `watchlist.json` o si muove di oltre ±7% in una settimana.

## Configurazione

- **Watchlist e soglie:** modifica `watchlist.json` (ticker Yahoo Finance, soglia di drawdown per titolo).
- **Segreti:** nessuna chiave è nel codice. Vanno inseriti in *Settings → Secrets and variables → Actions*: `GEMINI_API_KEY`, `SMTP_USER`, `SMTP_PASS` (password per le app di Google), `EMAIL_TO`.
- **Test:** *Actions → AI Market Radar → Run workflow* con l'opzione "Invia solo un'email di test".

## Stack

Python 3.12 · yfinance · Google Gemini API · SMTP Gmail · GitHub Actions

## Note

Progetto sviluppato come esercizio di automazione dei processi, con il supporto di strumenti di AI generativa per la scrittura del codice; la logica delle metriche e la configurazione sono documentate qui sopra e verificabili nel codice.

## Esempio di report

_Aggiungi qui uno screenshot di un'email reale (togli indirizzi e dati personali)._
