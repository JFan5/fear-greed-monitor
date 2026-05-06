# Fear & Greed Monitor

Monitors the **CNN Fear & Greed Index** and the **VIX**, and sends an email alert when either crosses configured thresholds.

## What it does

- Fetches the latest CNN Fear & Greed Index from CNN's public dataviz endpoint.
- Fetches the latest VIX close from Yahoo Finance.
- Compares both against `LOW` / `HIGH` thresholds.
- Sends an email alert via SMTP (Gmail by default) when a threshold is crossed.
- State is persisted in `state.json` so you only get alerted on **transitions** (no spam every run).
- Runs locally, on cron, or on a GitHub Actions schedule.

## Default thresholds

| Indicator | Low (extreme fear / calm) | High (extreme greed / panic) |
|-----------|---------------------------|------------------------------|
| Fear & Greed Index (0–100) | `< 25` | `> 75` |
| VIX                        | `< 15` | `> 25` |

All overridable via env vars — see `.env.example`.

## Quick start (local)

```bash
git clone <your-repo-url> fear-greed-monitor
cd fear-greed-monitor
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env: fill in SMTP_USER, SMTP_PASSWORD (Gmail app password), ALERT_TO
python -m src.main
```

## Gmail app password

If `SMTP_USER` is a Gmail address, you must use a [Google App Password](https://myaccount.google.com/apppasswords), **not** your normal Gmail password. Enable 2FA first, then generate a 16-character app password and put it in `SMTP_PASSWORD`.

## Run on GitHub Actions (recommended)

1. Push this repo to GitHub.
2. In repo **Settings → Secrets and variables → Actions**, add secrets:
   - `SMTP_USER` — e.g. `you@gmail.com`
   - `SMTP_PASSWORD` — Gmail app password
   - `ALERT_TO` — destination email (can be the same as `SMTP_USER`)
   - *(optional)* `FG_LOW`, `FG_HIGH`, `VIX_LOW`, `VIX_HIGH` to override defaults
3. The workflow in `.github/workflows/monitor.yml` runs hourly during US market hours and commits the updated `state.json` back to the repo so transitions are deduped across runs.

## Files

- `src/fetchers.py` — CNN F&G + VIX fetchers
- `src/alerts.py` — SMTP email sender + alert logic
- `src/state.py` — JSON state persistence
- `src/main.py` — entrypoint
- `.github/workflows/monitor.yml` — hourly cron
