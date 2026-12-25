# MediGem

An offline helper for small rural clinics. A health worker types a patient's symptoms and adds a photo: a lab report, an ECG, a prescription or a wound. **Fixed rules look for an emergency first.** Only if none is found does a small AI model on the same computer write an assessment, and a clinician decides what to do with it.

This eye chart shows how well those rules can see.

<picture>
<source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="docs/readme/still/eye-chart-dark.svg">
<source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/eye-chart-light.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/readme/eye-chart-dark.svg">
<img src="docs/readme/eye-chart-light.svg" width="100%" alt="An eye chart of symptoms. Sharp, so the rules catch them: chest pain, snake bite, can't breathe, swallowed poison. Blurred, so the rules miss them: my chest feels heavy, vomiting blood, drank bleach, seene mein dard.">
</picture>

Every line was typed into the real rules, and [a test](tests/test_readme_claims.py) keeps the chart true. The last line is "chest pain" in Hindi.

**[Try the live demo](https://medigem.vercel.app)** · [Try to break it](#try-to-break-it) · [Where it fails](#where-it-fails) · [Run it](#run-it)

> [!WARNING]
> Not for real patients. No clinician has tested whether its answers are right.

## Try to break it

Type any symptom and see if the rules catch it. This needs Python 3.12 or newer, and no AI model.

```bash
git clone https://github.com/reshmanth-sai/MediGem.git && cd MediGem
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-api.txt
python scripts/try_gate.py "chest pain" "drank bleach"
```

```
CAUGHT      chest pain  ->  call ambulance (R-CARDIAC-01), the AI is never asked
NOT CAUGHT  drank bleach  ->  no rule fires, it goes on to the AI
```

Run it with no words after it to keep typing. If you find an emergency it misses, [open an issue](https://github.com/reshmanth-sai/MediGem/issues) with the exact words.

## How it works

```mermaid
flowchart TD
    A[Symptoms, vitals, photo] --> B{11 emergency rules}
    B -- match --> R[Refer now<br/>AI is never asked]
    B -- no match --> C[Read the photo]
    C --> D[gemma3:4b on this computer]
    D --> E{Right format?<br/>No doses, no diagnosis?}
    E -- yes --> F[Assessment]
    E -- no --> G[Marked DEGRADED]
    F --> H[Clinician approves, changes or rejects]
    G --> H
```

- **Rules go first** because a confident wrong answer does the most harm in an emergency. Rules can be read, tested and fixed.
- **The AI has to fit a form.** An answer in the wrong format, or one with a medicine dose or a firm diagnosis, is marked DEGRADED instead of shown as a normal result.
- **A person decides.** Each case keeps a history of who changed what, and when.

![A stored case in MediGem: the AI's assessment on the left, and the clinician's buttons to sign off, sign off with changes, or reject on the right](docs/screenshots/results.webp)

## Where it fails

<picture>
<source media="(prefers-color-scheme: dark)" srcset="docs/readme/haemoglobin-dark.svg">
<img src="docs/readme/haemoglobin-light.svg" width="100%" alt="The lab report says haemoglobin 13.8, inside its normal range of 13.5 to 17.5. The AI said Low Hemoglobin, and that answer passed every check.">
</picture>

**The AI can be wrong and still pass.** This is from the project's own [recorded run](frontend_v2/components/landing/data/capture.json) on a [sample report](sample_data/reports/cbc_lab_report.png). The checks look at format and safety wording. They can't tell whether a statement is true.

**The rules match words, not meaning.**

| Typed | What happens | Why |
|---|---|---|
| "vomiting blood", "drank bleach" | Missed | Not in the word list |
| "child swallowed a battery" | Missed | Not in the word list |
| "cannot feel my left side" | Missed | A stroke sign, in words the list doesn't have |
| "seene mein dard" | Missed | There is no Hindi word list yet |
| "no chest pain" | Ambulance | The rules don't understand "no" |

**Other limits:** handwriting isn't read reliably, patient data isn't encrypted on disk, and it is built for one computer in one clinic. The full list is in [Limitations](docs/LIMITATIONS.md).

## What was measured

| | Result | How |
|---|---|---|
| Rules find an emergency | **0.2 ms** (middle value) | 5,000 checks |
| Photo to finished assessment | **9.1 s** (middle value), 7.9 to 11.4 s | 80 runs: 20 for each of 4 photo types |
| Answers in the right format | **80 of 80** | The same 80 runs |
| Answers that are medically right | **Not measured** | Needs clinicians and a labelled set |

Measured on an Apple M5 laptop on 16 September 2026. A computer without a graphics chip will be much slower. [How to repeat it](docs/EVALUATION.md).

## Run it

**1. Start the server and the AI.** With [Docker](https://docs.docker.com/get-docker/), from the project folder:

```bash
docker compose up
```

The first start downloads the AI model, which is a few GB. After that it works without internet. The server runs at `http://localhost:8000`.

<details>
<summary>Without Docker</summary>

Install Python 3.12 or newer, [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) (reads text in photos) and [Ollama](https://ollama.com) (runs the AI). Then:

```bash
ollama pull gemma3:4b
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-api.txt
uvicorn backend.api.app:app --port 8000
```

</details>

**2. Start the app** in a second terminal. This needs Node 20 or newer:

```bash
cd frontend_v2
cp .env.example .env.local
npm ci
npm run dev
```

Open http://localhost:3000/workstation. If the server isn't running, the app shows example patients and replays recorded runs, and says so on screen. The live demo works the same way.

**Create the first account straight away.** Until one exists, anyone who can reach the server can use it. The first account is the admin.

<details>
<summary>Settings</summary>

| Variable | What it does |
|---|---|
| `MODEL_NAME` | AI model to use. Default `gemma3:4b` |
| `MEDIGEM_DB_PATH` | Where cases are saved. Default `data/medigem.db` |
| `MEDIGEM_DOCS_DIR` | Where files attached to cases are saved |
| `MEDIGEM_API_KEY` | If set, `POST /gate/evaluate` needs it as `X-API-Key` |
| `MEDIGEM_ANALYZE_PER_MINUTE` | Analyses allowed per minute for each client. Default 6 |
| `MEDIGEM_CORS_ORIGINS` | Extra websites allowed to call the server |
| `MEDIGEM_COOKIE_SAMESITE` | Set to `none` if the app and server are on different HTTPS addresses |

</details>

<details>
<summary>API and roles</summary>

With the server running, every route is listed at http://localhost:8000/docs. The main ones:

| Route | What it does |
|---|---|
| `POST /gate/evaluate` | Run only the emergency rules |
| `POST /analyze` | Run everything and save the case |
| `GET /cases`, `GET /cases/{id}` | Read saved cases |
| `POST /cases/{id}/review` | Approve, change or reject |
| `GET /cases/{id}/events` | The history of one case |

There are four roles, lowest first: ANM (nurse), CHO (community health officer), MO (medical officer) and admin. Reviewing needs CHO or above, deleting needs MO or above, and managing users needs admin.

</details>

<details>
<summary>Tests</summary>

```bash
# rules, safety checks, server, accounts
pip install -r requirements.txt
MEDIGEM_DB_PATH=:memory: pytest

# app
cd frontend_v2
npm test && npm run type-check && npm run lint && npm run gate && npm run build:verify

# the app in a real browser, on desktop and phone sizes
npx playwright install chromium
npm run e2e
```

Two tests need the AI model and are skipped when it isn't running.

</details>

## Where things are

| Folder | What's inside |
|---|---|
| [`backend/emergency/`](backend/emergency) | The rules. Start with [`rules.json`](backend/emergency/rules.json) |
| [`backend/reasoning/`](backend/reasoning) | The AI's instructions, the answer format and the safety check |
| [`backend/api/`](backend/api), [`backend/store/`](backend/store) | Server, saved cases and accounts |
| [`frontend_v2/`](frontend_v2) | The app and the website |
| [`evaluation/`](evaluation) | The script behind the measured numbers |

More: [Architecture](docs/ARCHITECTURE.md) · [Safety design](docs/SAFETY.md) · [Limitations](docs/LIMITATIONS.md) · [Roadmap](docs/ROADMAP.md) · [Evaluation](docs/EVALUATION.md)

[Apache 2.0](LICENSE). Uses Google's Gemma 3 model, which has [its own terms](https://ai.google.dev/gemma/terms).
