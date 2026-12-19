# ParkSaathi Nagpur — 90-Second Demo Script

## Setup (30 sec before judges arrive)
- Run `uvicorn app.main:app --reload`
- Keep two tabs open side by side:
  - Tab 1: `http://127.0.0.1:8000/chat` (or your phone on WhatsApp Sandbox)
  - Tab 2: `http://127.0.0.1:8000/admin` (already signed in with `admin` / `ADMIN_PASSWORD`)

---

## Walkthrough (90 seconds)

### 0:00 – 0:15 | The Problem
> "In Nagpur's Sitabuldi, Dharampeth, and Sadar, drivers park right on the main road because they don't know which side lanes are legal and free. Installing sensors on every lane costs too much, and drivers won't install another app."

### 0:15 – 0:35 | English + Location Pin Demo (`/chat` or WhatsApp)
1. Click **Pick a demo location → Variety Square → Send Pin** (or send a WhatsApp pin).
2. Point out the reply:
   - Top 3 side lanes within 600 m (skips FULL lanes!)
   - Walking distance & minutes (~80 m/min)
   - Freshness timestamp (`updated 8 min ago`) + Google Maps link

### 0:35 – 0:50 | Local Language Demo (Marathi & Hindi)
1. Tap the chip **`धरमपेठ जवळ पार्किंग कुठे आहे?`** (Marathi) — bot replies in **Marathi**!
2. Tap **`सीताबर्डी में पार्किंग कहाँ है?`** (Hindi) — bot replies in **Hindi**!
3. *(If Groq key configured)* Send a quick WhatsApp voice note — bot echoes `I heard: "..."` and replies in the same language.

### 0:50 – 1:05 | One-Tap Crowdsourced Feedback
1. Click **`1 • I Parked`** (or reply `1`).
2. Explain: *"That decrements free slots in real time, keeps data fresh with zero hardware, and logs one car kept off the main street."*

### 1:05 – 1:25 | Admin Dashboard & Impact (`/admin`)
1. Switch to `/admin` and hit **Refresh**.
2. Show the color-coded Leaflet map (green/yellow/red/grey) and click a lane popup to show **Mark Full / Mark Free** override.
3. Click **Simulate demo traffic** — point out the yellow **SIMULATED** label and show requests by area, language, and *Main-Street Cars Avoided*.

### 1:25 – 1:30 | Close with Honest Scaling
> "All seed lanes are clearly marked placeholder (`verified=false`) until verified with NMC/traffic police. We start with 5 pilot lanes + shopkeepers, add QR check-ins, then cameras only on busy lanes, and finally NMC integration."
