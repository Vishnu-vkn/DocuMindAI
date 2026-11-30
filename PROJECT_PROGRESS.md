# DocuMind AI — Project Progress

## Current position
- **Milestone:** 1 — Project foundation
- **Last completed step:** Step 10 — environment-based configuration
- **Status:** All Milestone 1 steps done. Final review (explain-back of the setup) pending before starting Milestone 2.

## Completed work

### Step 1 — Environment check
- Verified on the learner's Windows machine: Python 3.12.x, Node, npm, Git (reported working by the learner).
- Plain `pip` is not on PATH, but `python -m pip` works. Decision: always use `python -m pip ...`.

### Step 2 — Project root
- Created `C:\Users\vvinodan\projects\DocuMindAI`.

### Step 3 — Git and `.gitignore`
- `git init -b main`, root `.gitignore` committed, repo pushed to a private GitHub repository (`Vishnu-vkn/DocuMindAI`).
- `.gitignore` covers: `.env` files (except `.env.example`), `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `node_modules/`, `dist/`, `storage/`, `.vscode/`, OS clutter.

### Step 4 — Virtual environment
- Created `backend/` and `backend/.venv`; activated with `.\.venv\Scripts\Activate.ps1` (VS Code also auto-activates it in new terminals).
- Verified (reported): `(.venv)` prefix, `python` resolves into `.venv`, Python 3.12.x, `.venv` not listed by `git status`.

### Step 5 — FastAPI and Uvicorn
- Installed into the venv. `backend/requirements.txt` lists only direct dependencies, pinned with `==` (fastapi 0.165.0, uvicorn 0.54.0 at install time).

### Step 6 — First endpoint
- `backend/app/main.py`: FastAPI app with `GET /health` returning `{"status": "ok"}`.
- Run with `python -m uvicorn app.main:app --reload` from `backend/`.
- Verified (reported): `/health` and `/docs` worked, unknown URL returned 404 `{"detail":"Not Found"}`.

### Step 7 — React frontend scaffold
- Generated `frontend/` with `npm create vite@latest frontend -- --template react-ts` (TypeScript kept, learner is learning it as we go).
- Prompt choices: ESLint as linter; Vite DevTools not added.
- Verified (reported): dev server at `http://localhost:5173`, edits appear without refresh (HMR). `node_modules` is ignored by both `.gitignore` files; `package-lock.json` is committed.

### Step 8 — Frontend calls backend
- Added Axios. `frontend/src/services/api.ts` (`getHealth`, `HealthResponse` interface, base URL from `VITE_API_BASE_URL` with a localhost fallback). `frontend/src/App.tsx` shows backend status using `useState`/`useEffect`.
- Verified (reported): first attempt failed with a CORS error while the Network tab showed 200, as predicted.

### Step 9 — CORS
- Added `CORSMiddleware` in `backend/app/main.py` with an explicit origin list (not `*`) and `GET` only.
- Verified (reported): page shows `Backend status: ok` after the fix.
- Concept understood (learner's explanation): the browser blocks JavaScript from reading cross-origin responses unless the server allows the origin.

### Step 10 — Configuration
- Added `pydantic-settings`. `backend/app/config.py` defines `Settings` (`app_name`, `allowed_origins`), loaded from environment/`.env` with defaults in code.
- `backend/.env.example` and `frontend/.env.example` committed with safe placeholders. No real `.env` has been created yet (not needed until secrets exist).

## Files added/changed
- Root: `.gitignore`, `PROJECT_PROGRESS.md`; `CLAUDE.md` kept local by the learner's choice (not committed).
- Backend: `requirements.txt`, `app/main.py`, `app/config.py`, `.env.example`
- Frontend: Vite scaffold, `package.json`, `package-lock.json`, `src/App.tsx`, `src/services/api.ts`, `.env.example`

## Commands used (key ones)
- Backend: `python -m venv .venv`, `python -m pip install ...`, `python -m uvicorn app.main:app --reload`
- Frontend: `npm create vite@latest`, `npm install`, `npm install axios`, `npm run dev`
- Git: `git add <files>`, `git commit`, `git push`

## Decisions and reasons
- **Delivery order:** local first, CI at the end of Milestone 3, then Docker, extended CI, deployment/CD (recorded in `CLAUDE.md`).
- **Python 3.12; `python -m pip`:** compatibility with Milestone 4 libraries; avoids the PATH problem.
- **TypeScript kept:** matches the agreed stack; concepts taught as they appear.
- **ESLint over Oxlint:** template default, largest ecosystem, no concrete need for Oxlint's speed.
- **No Vite DevTools:** solves no current problem (avoid premature complexity).
- **Axios for API calls; all HTTP code in `src/services/`** so components never hold URLs.
- **Explicit CORS origins, `GET` only:** intentional, not a wildcard; widen when a feature needs it (e.g. `POST` for uploads).
- **`pydantic-settings` for config:** typed, validated, fails fast; extra dependency accepted.
- **Name specific files in `git add`.**

## Known issues / notes
- `CLAUDE.md` is not backed up in Git; keep a copy elsewhere.
- Leftover starter styles (`src/index.css`, `src/App.css`) have not been reviewed yet.
- Linting has not been run explicitly yet.
- The first local commit once used an auto-generated Git identity; corrected before pushing.

## Next step (not started)
- **Milestone 2, Step 1:** design the upload API (what a PDF upload request and response look like) before writing code.