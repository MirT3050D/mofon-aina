# Mofon'Aina — Daily Mana & AI Pastoral Companion

An offline-first, cross-platform mobile devotional application (**Ionic 8 + Vue 3 + Capacitor 6** frontend paired with a **Django 5 + DRF + PostgreSQL 16 + Vertex AI** backend) built around daily scripture meditations from *Mana Isan'andro*.

## Core Features
- **Automated Daily Devotional Ingestion:** Scheduled scraper for *Mana Isan'andro* with SHA-256 anti-duplicate verification (`202 Accepted` retry when source hasn't updated yet; `201 Created` on new devotional).
- **Memory-Enabled AI Pastor:** Deterministic 3-layer system prompt (Immutable Pastoral Core + Generational Age Tier + Persona & Language Overlay) with context injection from the user's last 3 completed summary cards, powered by Google Cloud Vertex AI (`gemini-2.5-flash`).
- **Generational Adaptation:** Birth-date onboarding calculates exact age tier (**Kids <13**, **Teens 13–17**, **Adults 18+**) for tailored language and reflection depth.
- **Spiritual Journal:** Structured takeaway cards (*Title, Core Lesson, Action Step, Prayer*) saved alongside full archived dialogue.
- **3-Tier Verse Recall Game:** Missing-word Bible memory game drawn from verses you've read (*Level 1: Choice*, *Level 2: Scrambled Tiles*, *Level 3: Accent-Tolerant Recall*).
- **Tiered Discipline Reminders & Focus Lock:** Gentle notification, persistent alarm, and in-app Focus Lock mode.
- **Offline-First Sync:** Instant IndexedDB reads via Dexie.js with automatic offline message queuing and background sync on reconnect.
- **Editorial Design ("Tactile Parchment & Warm Ink"):** Daylight *Parchment* and Evening *Candlelight* themes with `Newsreader` serif scripture typography and `Plus Jakarta Sans` UI typography.

## Project Structure
```text
mofon-aina/
├── BLUEPRINT.md            # Master specification
├── docker-compose.yml      # Local PostgreSQL 16 + Django dev stack (127.0.0.1 only)
├── .env.example            # Required environment variables
├── backend/                # Django 5 + DRF + Vertex AI + Scraper
└── frontend/               # Ionic 8 + Vue 3 + Pinia + Dexie.js + Capacitor 6
```

## Quick Start

### Backend (Django 5 + DRF)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_mana
python manage.py runserver 127.0.0.1:8000
```

### Frontend (Ionic 8 + Vue 3 + Vite)
```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

### Running Tests
```bash
# Backend tests
cd backend && source .venv/bin/activate && python manage.py test

# Frontend unit tests & production build
cd frontend && npm run test && npm run build
```

## GCP Production Deployment
- **Cloud Run:** Deploy `backend/Dockerfile` with Secret Manager env vars (`DJANGO_SECRET_KEY`, `DATABASE_URL`, `SCHEDULER_SECRET`, `GCP_PROJECT_ID`, `GCP_LOCATION`, `DJANGO_DEBUG=false`).
- **Cloud Scheduler:** Configure daily job at `04:00 EAT` (and hourly retries `05:00–09:00 EAT`) sending `POST /api/internal/scrape-mana/` with header `X-Scheduler-Secret`.
- **Vertex AI:** Enable `aiplatform.googleapis.com` and grant the Cloud Run service account `roles/aiplatform.user`.

## Security Highlights
- Argon2 password hashing + 12-character minimum password policy.
- Cookie-based Django session authentication (`HttpOnly`, `SameSite=Lax`, `Secure` + `__Host-` prefix in production) with CSRF protection enforced on all state-changing routes (no tokens stored in `localStorage`).
- DRF rate limiting across all endpoints and strict per-user object ownership checks.
- Strict Content Security Policy (CSP), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Permissions-Policy`, and CORS origin allow-listing.
- SSRF allow-list validation on the *Mana Isan'andro* scraper.
