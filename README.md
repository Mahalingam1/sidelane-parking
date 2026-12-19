# ParkSaathi Nagpur

**WhatsApp-first side-lane parking finder** that helps drivers find legal, unused side-lane parking near Nagpur's busy main streets (**Sitabuldi, Dharampeth, and Sadar**) — with zero app installs and zero street hardware.

---

## Problem
On Nagpur's busiest commercial roads (Sitabuldi, Dharampeth, Sadar), drivers park along the kerb at peak hours and cause severe congestion. Meanwhile, nearby side lanes have empty legal parking spots that drivers **don't know about, can't verify, and don't trust**.

## Solution
A driver sends a **WhatsApp message** — a location pin, a landmark/area name, or a voice note in **English, Hindi, or Marathi**. ParkSaathi replies with the **2–3 nearest side-lane parking spots**, including:
- walking distance & estimated walk time (~80 m/min)
- direct Google Maps link
- freshness-decayed status (`✅ Free`, `🟡 Likely free`, `🔴 Full`, `⚪ Unverified`) and `"updated X min ago"`

After parking, the driver replies **`1`** (parked) or **`2`** (lane full) to keep data fresh and count one more car kept off the main street.

---

## Architecture

```mermaid
flowchart LR
    D["Driver (WhatsApp)"] -->|Pin / Text / Voice| T["Twilio Sandbox"]
    T -->|POST /webhook/whatsapp| API["FastAPI App"]
    W["Web Chat Simulator (/chat)"] -->|POST /api/chat| API
    API -->|Voice audio| G["Groq Whisper (whisper-large-v3)"]
    API --> B["Bot Engine + i18n (EN/HI/MR)"]
    B --> S["Services: Haversine, Decay, Load Spread, RapidFuzz"]
    S --> DB[("SQLite (SQLAlchemy)")]
    A["Admin Dashboard (/admin)"] -->|Basic Auth + Leaflet Map| API
```

---

## ⚠️ Placeholder Seed Data Assumption
**All 18 seeded side lanes and 14 landmarks use approximate coordinates and placeholder capacities.**
Every lane in `seed.py` is explicitly marked:
- `verified = False`
- `notes = "PLACEHOLDER - verify on ground with NMC/traffic police before real use"`

Do **not** deploy these coordinates to live drivers before verifying legal parking zones, timings, and capacities on the ground with the Nagpur Municipal Corporation (NMC) and Nagpur Traffic Police.

---

## Quick Start (Local)

```bash
pip install -r requirements.txt
cp .env.example .env          # On Windows PowerShell: Copy-Item .env.example .env
python seed.py
uvicorn app.main:app --reload
```

Open in your browser:
- **Web Chat Simulator (fallback demo, no Twilio needed):** http://127.0.0.1:8000/chat
- **Admin Dashboard (Basic Auth):** http://127.0.0.1:8000/admin
  - Default username: `admin`
  - Default password: value of `ADMIN_PASSWORD` in `.env` (default `parksaathi-admin`)
- **Health check:** http://127.0.0.1:8000/health

Run tests:
```bash
pytest -v
```

---

## Connecting Twilio WhatsApp Sandbox + ngrok

1. Create a free Twilio account and open **Messaging → Try it out → Send a WhatsApp message**.
2. Save your **Account SID** and **Auth Token** into `.env` (`TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`).
3. Keep the server running on port 8000, and in a second terminal run:
   ```bash
   ngrok http 8000
   ```
4. Copy the HTTPS forwarding URL (e.g. `https://abcd-1234.ngrok-free.app`).
5. In the Twilio Sandbox settings, set **"When a message comes in"** to:
   - URL: `https://abcd-1234.ngrok-free.app/webhook/whatsapp`
   - Method: `HTTP POST`
6. Join the sandbox from your phone by sending the `join <two-words>` code shown in Twilio to the sandbox number.
7. Optional: set `TWILIO_VALIDATE=true` in `.env` to enforce `X-Twilio-Signature` validation (leave `false` for local `curl` testing).

### Quick `curl` Webhook Test (Local)
```bash
curl -X POST http://127.0.0.1:8000/webhook/whatsapp \
  -d "From=whatsapp:+919999900001" \
  -d "Body=Variety Square"
```

---

## Environment Variables

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `PHONE_HASH_SALT` | Yes (prod) | `dev-insecure-salt-change-me` | Salt for SHA-256 hashing of phone numbers (raw numbers are never stored) |
| `ADMIN_USERNAME` | No | `admin` | HTTP Basic Auth username for `/admin` |
| `ADMIN_PASSWORD` | Yes (prod) | `parksaathi-admin` | HTTP Basic Auth password for `/admin` |
| `DATABASE_URL` | No | `sqlite:///./parksaathi.db` | SQLAlchemy database connection URL |
| `TWILIO_ACCOUNT_SID` | For voice download | *(blank)* | Used with Basic Auth to fetch Twilio `MediaUrl0` audio |
| `TWILIO_AUTH_TOKEN` | For voice / signature check | *(blank)* | Used for Twilio media download and webhook signature validation |
| `TWILIO_VALIDATE` | No | `false` | When `true`, verifies `X-Twilio-Signature` on `/webhook/whatsapp` |
| `GROQ_API_KEY` | For voice notes | *(blank)* | Groq API key for `whisper-large-v3` auto-detect transcription; degrades gracefully if missing |
| `LOG_LEVEL` | No | `INFO` | Python logging verbosity |

---

## How Impact Is Measured

The admin dashboard (`/admin`) aggregates real logged rows from `request_logs` and `reports`:
- **Requests Today:** total incoming location/text/voice queries today (split into real vs simulated)
- **Suggestions Made:** queries that successfully returned nearby side-lane options within 600 m
- **Parked Confirmations (`1`):** driver tap-backs verifying they parked in a suggested side lane
- **Estimated Main-Street Cars Avoided:** equal to `PARKED` confirmations (cars diverted off main kerb lanes)
- **Average Walking Distance Suggested:** mean Haversine distance (m) of the top suggested lane
- **Breakdowns:** demand by **area** (Sitabuldi / Dharampeth / Sadar), **language** (EN / HI / MR), and **input type** (location / text / voice)

> Clicking **Simulate demo traffic** inserts clearly labelled `is_simulated=true` rows so judges can see the dashboard charts live; a yellow banner explicitly flags whenever simulated rows are present.

---

## Privacy & Security
- Raw phone numbers are **never** stored — every sender ID is hashed with salted SHA-256 (`PHONE_HASH_SALT`).
- Admin dashboard and override endpoints are protected by HTTP Basic Auth (`ADMIN_PASSWORD`).
- Optional `X-Twilio-Signature` verification is supported behind ngrok / reverse proxies (`X-Forwarded-Proto` / `X-Forwarded-Host`).

---

## Honest Limitations
- Placeholder lane coordinates and capacities (no live NMC feed yet).
- Crowdsourced reports decay with time (45 min → `LIKELY_FREE`, 2 hr → `UNKNOWN`), so low-traffic lanes can go stale until confirmed.
- No automatic departure detection yet (only `PARKED` and `FULL` confirmations + admin override).
- Walking distance uses straight-line Haversine distance at ~80 m/min rather than pedestrian street routing.
- Voice notes depend on a Groq API key and Twilio credentials; without them the bot asks the user to type or share a location pin.
- SQLite is ideal for a single-instance pilot; migrate to PostgreSQL for multi-instance production scaling.

---

## Start Small and Grow Roadmap

| Phase | Scope | How It Works |
| --- | --- | --- |
| **Phase 1: 5 Pilot Lanes** | Sitabuldi & Dharampeth hotspots | Verify 5 legal side lanes with traffic police; onboard nearby shopkeepers/watchmen to tap `1`/`2` twice an hour via WhatsApp. |
| **Phase 2: QR Check-Ins** | Lane entrance signboards | Place waterproof QR codes at each side-lane entrance that open a pre-filled WhatsApp message ("Parked at Lane X") for effortless one-tap updates & departure logs. |
| **Phase 3: Camera Occupancy** | High-volume busy lanes | Pilot low-cost edge vision on municipal/shop CCTV feeds to count free slots automatically and feed the same FastAPI lane status API. |
| **Phase 4: NMC Integration** | City-wide Nagpur rollout | Integrate with NMC / Smart City parking systems, add official no-parking geofences, peak-hour enforcement alerts, and optional paid/reserved slots. |

---

## Deploy (Docker / Render)

### Docker
```bash
docker build -t parksaathi-nagpur .
docker run -p 8000:8000 --env-file .env parksaathi-nagpur
```

### Render
Push this repo to GitHub and click **New → Blueprint** using the included `render.yaml`. Fill in `TWILIO_*` and `GROQ_API_KEY` if using WhatsApp voice notes.

### Vercel
Includes `vercel.json` and `api/index.py`. On Vercel, `app/config.py` automatically stores SQLite in `/tmp/parksaathi.db` and seeds on cold start. For persistent data across cold starts, set `DATABASE_URL` to a hosted Postgres database (e.g. Neon or Supabase).
```bash
npm i -g vercel
vercel --prod
```
