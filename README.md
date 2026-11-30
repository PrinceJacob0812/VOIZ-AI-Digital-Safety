# VOIZ — Speak Up. Stay Protected.

VOIZ is a voice-first digital safety prototype for people in India. Users describe a suspicious call, message, link or payment request in their own words. VOIZ identifies common warning signs, explains why they matter and offers practical next steps.

> **Prototype notice:** VOIZ uses transparent, local heuristic rules. It is an awareness aid, not a bank, law-enforcement service, forensic scanner or guarantee that a message is safe.

## Core flow

1. Choose a speech language (English, Tamil or Hindi, subject to browser/device support).
2. Tap the microphone and describe what happened, or type a description.
3. Review/edit the transcription.
4. Select **Check for warning signs**.
5. Review the risk level, matched indicators and recommendations.
6. Listen to the response using device text-to-speech.

## Run with Docker Compose

Requirements: Docker Engine/Desktop with the Compose plugin.

```bash
docker compose up --build
```

Open **http://localhost:3000**. The evaluator-facing web service is exposed on port **3000**. The API is internal to the Compose network and is proxied by Nginx.

Health endpoints:
- Web: `http://localhost:3000/`
- API health via web proxy: `http://localhost:3000/health`

Stop:

```bash
docker compose down
```

No `.env` file or secret API key is needed. `.env.example` documents optional future integrations.

## Run locally without Docker

Backend:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

For local Vite development, add a proxy in `frontend/vite.config.js` or run the Compose setup. The production Docker setup already proxies `/api` to FastAPI.

## Tests

From `backend/`:

```bash
python -m unittest discover -s tests -v
```

## Example scenarios

- “Someone called me asking for my UPI PIN to receive money.”
- “The caller asked me to tell my OTP immediately.”
- “They asked me to install AnyDesk and share my phone screen.”
- “I received a message asking me to update KYC through a link.”

## Voice and browser support

Speech recognition uses the browser's Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) and may not be available in every browser or device. Chrome on Android commonly provides support, but availability, language packs, network conditions and accent recognition vary. If speech recognition is unavailable or fails, users can type the description. Speech playback uses the browser's Speech Synthesis API and installed voices.

The app does not record audio files or send microphone audio to the VOIZ backend. Browser speech recognition may be processed by the browser/vendor speech service according to that service's own privacy terms. The user must tap the microphone to start listening.

## Detection design and limitations

The API normalizes text and matches a small set of warning patterns: OTP requests, UPI PIN requests, banking-secret requests, remote-access requests, urgency, unexpected prize/fee language, unsolicited KYC requests, suspicious-link language and unexpected payment requests. Multiple indicators raise the score.

- HIGH: score 5 or above
- SUSPICIOUS: score 2–4
- LOW: score 0–1

These thresholds are prototype heuristics, not statistically validated accuracy claims. A LOW result does **not** mean an interaction is safe. A real deployment needs representative, consented testing across languages and dialects, ongoing rule/model evaluation, security review and a clear escalation path.

## Privacy and safety

- Do not enter real OTPs, UPI PINs, passwords, CVVs or full card numbers.
- No user account or persistent conversation database is implemented in this prototype.
- The backend processes the text submitted for the current analysis and returns a result.
- Avoid collecting or retaining sensitive personal data in future versions.
- Verify financial requests by opening the official bank/service app or using contact details from its official website/card.
- In India, users can report cyber financial fraud through the official national cybercrime reporting portal or helpline 1930. Use official government channels and verify current instructions.

## Architecture

- React + Vite: mobile-first interface and browser voice APIs
- FastAPI: JSON analysis endpoint and health endpoint
- Rule engine: explainable local warning-signal matching
- Nginx: serves the built frontend and proxies `/api` to FastAPI
- Docker Compose: one-command startup

## Repository checklist for the hackathon

- [ ] Make the repository public.
- [ ] Ensure `docker-compose.yml` is in the repository root.
- [ ] Test `docker compose up --build` on a clean machine.
- [ ] Confirm the app opens at port 3000 and `/api/analyze` works through the web proxy.
- [ ] Keep `.env` and all secrets out of Git; commit only `.env.example`.
- [ ] Record a public/unlisted YouTube demo of the real working flow (maximum 3 minutes).
- [ ] Upload the pitch deck PDF (maximum 30 pages and 10 MB).
- [ ] Keep the repository and demo accessible through the evaluation period.

## License

MIT. See `LICENSE`.
