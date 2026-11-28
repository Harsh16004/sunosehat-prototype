# SunoSehat — Spoken After-Visit Guide Prototype

**SunoSehat** turns a doctor's fast-paced closing instructions into a clinician-confirmed spoken voice guide in the family's own language (Bhojpuri, Hindi, Bengali, Odia, or English), paired with a strictly grounded voice/text Q&A assistant for rural patients and attendants who cannot read English prescriptions.

## Quick Start (One Command with Docker)

No API keys or `.env` file required.

```bash
docker compose up --build
```

Then open **http://localhost:3000** in Chrome or Edge (recommended for built-in browser Web Speech synthesis and voice recognition).

## Local Run Without Docker

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open **http://localhost:3000**.

## Key Features in This Prototype

1. **Village Mode (Patient & Attendant View)**
   - Pre-loaded with realistic confirmed visits (TB DOTS in Bhojpuri, Type-2 Diabetes in Odia).
   - One-tap **Play Voice Guide** with slow/normal/fast speed controls and section-by-section highlighting.
   - **Replay Counter** and **Today's Medicine Checklist** persisted in SQLite (`data/sunosehat.db`).
   - **Shareable Village Link** (`/?visit=SS-TB-101`) and **WhatsApp Share**.
   - **Voice & Text Q&A with Non-Improvisation Guardrail**: Answers strictly from the doctor-confirmed visit record. Questions outside the confirmed record (e.g., asking to take an unprescribed medicine) are safely refused and redirected to the clinic.

2. **Clinic Mode (10-Second Doctor / Nurse Workflow)**
   - Explicit patient/attendant consent check.
   - Voice dictation or one-click realistic clinic presets (TB, Diabetes, Hypertension).
   - Automatic deterministic extraction of medicines, timings, diet, warning signs, and follow-up date.
   - **One-Tap Confirm & Publish Voice Guide** — locks the record and immediately opens the playable Village Guide.

3. **Zero-Key Architecture**
   - Starts and runs fully offline/locally without `OPENAI_API_KEY`, `BHASHINI_API_KEY`, or `WHATSAPP_API_TOKEN`.
   - Clicking **Auto-Send (API)** gracefully displays a `"WHATSAPP_API_TOKEN key not set"` message as required.
   - See `.env.example` for optional future integrations.

## Project Structure

```
sunosehat-prototype/
├── docker-compose.yml   # One-command startup on port 3000
├── Dockerfile           # Python 3.11-slim container
├── .env.example         # Optional placeholder environment variables
├── requirements.txt     # Flask + Gunicorn
├── app.py               # REST API & web server
├── db.py                # SQLite schema, seed data, dose & Q&A logs
├── language_engine.py   # Multilingual spoken guide builder & transcript parser
├── qa_engine.py         # Strictly grounded non-improvising Q&A engine
├── templates/index.html # Village Mode + Clinic Mode UI
└── static/
    ├── styles.css       # Accessible, high-contrast responsive UI
    └── app.js           # Web Speech API (TTS/STT) & interactive workflows
```
