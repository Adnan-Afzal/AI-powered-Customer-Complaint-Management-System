# AIVOA - AI-Powered Customer Complaint Management System

An AI-assisted **Customer Complaint** module for a pharmaceutical API/FDF (Active
Pharmaceutical Ingredient / Finished Dose Form) manufacturer's Quality Management
System (QMS). A quality reviewer pastes or uploads a raw customer complaint (email,
report, etc.), and an AI copilot - built with **LangGraph** and running on **Groq**
- extracts the structured fields, classifies the impacted facility area, drafts a
formal defect description, and runs a preliminary risk assessment, all shown live
in the form on the left.

> Built for the AIVOA Round 1 Full Stack Developer Assessment.

---

## 1. What this is solving (QMS background)

In a pharmaceutical QMS, **Complaint Management** is one of the core quality
processes (alongside Deviation Management, CAPA, Change Control, and Audit
Management). Regulations such as US FDA 21 CFR §211.198 and ICH Q7 require
manufacturers to have a written procedure for receiving, documenting,
investigating and resolving every quality-related customer complaint, and to
be able to trace a complaint back to the specific **batch/lot** and, where
relevant, the **Non-Product Materials (NPM)** - packaging, labels, printed
inserts - that may be implicated.

Today this intake step is almost entirely manual: a QA associate reads an
incoming email or scanned report and re-types the same details into the QMS
software by hand. This project automates that first step - **intake and
triage** - while leaving the actual investigation, CAPA, and disposition
decisions to a human QA reviewer, which is how real GMP-regulated processes
are expected to work (AI assists, humans decide).

The form is organized the way a real complaint intake record is:

1. **Product & Batch Identification** - what product, which batch, when it was
   made/expires, who reported it.
2. **Facility & Material Impact** - which manufacturing site block likely
   produced it, and whether any packaging/label (NPM) is implicated.
3. **Defect Analysis** - a formal, GMP-style written description of the defect,
   plus a preliminary AI risk assessment (Critical / Major / Minor) that a
   human reviewer confirms during triage.

## 2. Architecture

```
┌─────────────────────────────┐        HTTP/JSON        ┌──────────────────────────────┐
│  React + Redux Toolkit (SPA) │ ───────────────────────▶ │        FastAPI backend       │
│                              │ ◀─────────────────────── │                              │
│  - ComplaintForm (3 sections)│                          │  /api/complaints/extract     │
│  - AIVOACopilot (chat panel) │                          │  /api/complaints (CRUD)      │
└─────────────────────────────┘                          │  /api/complaints/site-blocks │
                                                            └───────────────┬──────────────┘
                                                                            │
                                                                            ▼
                                                            ┌──────────────────────────────┐
                                                            │      LangGraph pipeline       │
                                                            │                                │
                                                            │  extract_fields (llama-3.1-8b-instant) │
                                                            │        │                       │
                                                            │  classify_site_block           │
                                                            │  (llama-3.1-8b-instant)        │
                                                            │        │                       │
                                                            │  synthesize_defect_summary      │
                                                            │  (llama-3.3-70b-versatile)      │
                                                            │        │                       │
                                                            │  assess_risk                    │
                                                            │  (llama-3.3-70b-versatile)       │
                                                            └───────────────┬────────────────┘
                                                                            │  Groq API
                                                                            ▼
                                                            ┌──────────────────────────────┐
                                                            │     PostgreSQL database       │
                                                            │        (complaints)           │
                                                            └──────────────────────────────┘
```

**Why two different models?** Extraction and classification are pattern-matching
tasks (pull a batch number out of text, pick one of 5 fixed site names) - a
small, fast model (`llama-3.1-8b-instant`) handles these well and cheaply. Writing a
formal GMP-style defect narrative and judging risk severity benefit from a
stronger reasoning model, so those two nodes use `llama-3.3-70b-versatile`.
(See section 6 for a note on why this isn't `gemma2-9b-it`, the model
originally specified in the assessment brief.)

**Why LangGraph specifically?** Each step is its own node with its own typed
state, so the pipeline is inspectable and testable step-by-step (you can unit
test `assess_risk` without re-running extraction), and it's straightforward to
later add branches - e.g. a conditional edge that skips risk assessment for
already-closed batches, or a human-in-the-loop interrupt before submission.

## 3. Tech stack

| Layer          | Technology                                             |
|----------------|---------------------------------------------------------|
| Frontend       | React 18, Redux Toolkit, Vite, Inter (Google Fonts)     |
| Backend        | Python, FastAPI                                         |
| AI orchestration | LangGraph                                             |
| LLMs           | Groq - `llama-3.1-8b-instant` (extraction/classification), `llama-3.3-70b-versatile` (synthesis/risk) |
| Database       | PostgreSQL (via SQLAlchemy; MySQL is a one-line swap - see below) |

## 4. Repository structure

```
aivoa-complaint-system/
├── docker-compose.yml          # Local Postgres for development
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   ├── sample_complaints/      # 3 realistic demo complaints (txt)
│   └── app/
│       ├── main.py             # FastAPI app + CORS + startup
│       ├── config.py           # Env-driven settings
│       ├── database.py         # SQLAlchemy engine/session
│       ├── models.py           # Complaint ORM model
│       ├── schemas.py          # Pydantic request/response models
│       ├── reference_data.py   # Site blocks / NPM / risk level lists
│       ├── routers/
│       │   └── complaints.py   # /api/complaints endpoints
│       └── agents/
│           ├── state.py        # LangGraph shared state (TypedDict)
│           ├── nodes.py        # The 4 pipeline nodes (Groq calls)
│           └── graph.py        # StateGraph wiring + compiled graph
└── frontend/
    ├── package.json
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── index.css / styles.css
        ├── api/client.js        # Axios calls to the backend
        ├── store/               # Redux slices (complaint, chat)
        └── components/
            ├── ComplaintForm.jsx
            ├── FormField.jsx
            ├── StatusBadge.jsx
            ├── sections/         # The 3 form sections
            └── copilot/          # The AIVOA Copilot chat panel
```

## 5. Setup & running it locally

You'll need: **Python 3.10+**, **Node.js 18+**, and **Docker** (for Postgres) -
or a local Postgres install if you'd rather not use Docker.

### 5.1 Get a free Groq API key

1. Go to <https://console.groq.com/keys> and sign up / log in.
2. Create a new API key and copy it - you'll paste it into `backend/.env` below.

### 5.2 Start the database

```bash
docker compose up -d
```

This starts a Postgres container (see `docker-compose.yml`) with a database
called `aivoa_complaints`, matching the default `DATABASE_URL` below.

### 5.3 Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# now open .env and paste your real GROQ_API_KEY

uvicorn app.main:app --reload --port 8000
```

The API is now at `http://localhost:8000`. Interactive docs (auto-generated by
FastAPI) are at `http://localhost:8000/docs` - useful for testing
`/api/complaints/extract` directly with one of the sample complaints before
touching the frontend at all. Tables are created automatically on startup.

### 5.4 Frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env   # defaults already point at http://localhost:8000/api
npm run dev
```

Open `http://localhost:5173`. Paste the contents of one of the files in
`backend/sample_complaints/` into the chat box on the right (or use the
paperclip button to upload the `.txt` file directly) and press Enter/Send.
The AI's extracted fields will populate the form on the left; review/edit
them, then click **Submit Complaint to QMS** to persist the record to
Postgres.

## 6. Design notes & assumptions

- **Model substitution note**: the assessment brief specifies `gemma2-9b-it`
  for the fast extraction/classification steps. Groq has since decommissioned
  that model and officially recommends `llama-3.1-8b-instant` as its direct
  replacement (same speed/price tier, newer quality) - see
  <https://console.groq.com/docs/deprecations>. `GROQ_MODEL_EXTRACTION` in
  `app/config.py` is set accordingly; swap it back to `gemma2-9b-it` in one
  line if it's ever un-deprecated.
- **No OCR/production-grade PDF parsing** - per the assessment brief, this
  isn't required. The copilot accepts pasted text or plain-text file uploads
  (`.txt`/`.eml`); a real PDF/scanned-image intake would sit in front of this
  as a text-extraction step feeding the same `/api/complaints/extract`
  endpoint.
- **Dates are stored as free text** (e.g. `"March 2026"`), not strict date
  types, since complaint sources rarely use a consistent date format and the
  assessment doesn't require date-based reporting logic.
- **Status vs. risk level are separate concepts**: `risk_level` is the AI's
  *preliminary* severity read (Critical/Major/Minor), while `status` (e.g.
  "Pending Triage") reflects the human QA workflow state - every new
  complaint starts at "Pending Triage" regardless of AI risk output, matching
  how a real QA team would still manually confirm the disposition.
- **MySQL instead of Postgres**: change `DATABASE_URL` in `backend/.env` to
  e.g. `mysql+pymysql://user:password@localhost:3306/aivoa_complaints`, add
  `pymysql` to `requirements.txt`, and swap the `UUID` column type in
  `app/models.py` for a `CHAR(36)`/`String` column (MySQL has no native UUID
  type) - everything else is unchanged.

## 7. API reference (quick summary)

| Method | Path                          | Purpose                                         |
|--------|-------------------------------|--------------------------------------------------|
| POST   | `/api/complaints/extract`     | Run the LangGraph pipeline on raw text; returns fields, does **not** save |
| POST   | `/api/complaints`             | Persist a (reviewed/edited) complaint             |
| GET    | `/api/complaints`              | List all logged complaints                        |
| GET    | `/api/complaints/{id}`         | Get one complaint                                 |
| GET    | `/api/complaints/site-blocks`  | Reference data for the two dropdowns              |

Full interactive schema: `http://localhost:8000/docs` once the backend is running.

## 8. Pushing this to your own GitHub repository

```bash
cd aivoa-complaint-system
git init
git add .
git commit -m "AIVOA customer complaint management system"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```

(`.env` files are already excluded via `.gitignore` - don't commit your real
Groq API key.)

**Already pushed once and just need to update the repo (e.g. after this README
edit)?** You don't need `git init`/`remote add` again - from inside the project
folder:

```bash
git add .
git commit -m "Update README: document Groq model substitution"
git push
```
