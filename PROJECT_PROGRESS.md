# DocuMind AI — Project Progress

## Current position
- **Milestone:** 2 — PDF upload and document ingestion
- **Last completed step:** Milestone 2, Step 6 — database (PostgreSQL, SQLAlchemy model, Alembic migration, document records, list/detail endpoints)
- **Status:** Milestone 1 complete. Milestone 2: backend upload pipeline and persistence work end to end; frontend upload UI and tests still to do.

## Working agreement (learner's preferences)
- Windows + PowerShell + VS Code. Python 3.12 venv in `backend/`; use `python -m pip`, `python -m alembic`, `python -m uvicorn app.main:app --reload` (always from `backend/`).
- Since Dec 2026 the learner asked for **complete code** per step (no partial "your turn" tasks) with a beginner-friendly explanation and **questions and answers written by the assistant**. Keep explaining important decisions, and still pause for the learner's results before moving on.
- Never paste passwords or screenshots with secrets into chat.

## Milestone 1 — Project foundation (complete)
- Environment verified; project root `C:\Users\vvinodan\projects\DocuMindAI`; private GitHub repo `Vishnu-vkn/DocuMindAI`.
- Backend: venv, FastAPI + Uvicorn, `GET /health`, CORS with an explicit origin, `pydantic-settings` configuration, `.env.example`.
- Frontend: React + TypeScript + Vite (ESLint, no Vite DevTools), Axios client in `src/services/api.ts`, `App.tsx` shows backend status.
- Learner explained the setup back (venv vs `node_modules`, start/stop steps, page-load trace, `.env` vs `.env.example`).

## Milestone 2 — PDF upload and ingestion

### Plan (revised)
1. Design the upload API — done
2. Extract text per page with PyMuPDF — done
3. Settings and validation checks — done
4. Safe file storage helper — done
5. `POST /api/documents` upload endpoint — done
6. Database: 6a PostgreSQL setup, 6b SQLAlchemy + model, 6c Alembic migration, 6d records + list/detail endpoints — done
7. Frontend upload UI and document list — **next**
8. Tests (Pytest) and error handling — then Milestone 2 is complete

### Step 1 — API design (decisions)
- Endpoints under `/api/documents`: `POST` (multipart field `file`), `GET` (list), `GET /{id}`, `GET /{id}/pages` (not built yet).
- Record: `id` (UUID), `original_filename`, `size_bytes`, `page_count`, `status` (`processing`/`ready`/`failed`), `pages_without_text`, `created_at`. Page numbers are 1-based.
- A scanned (no-text) page is a **warning, not an error**: upload succeeds and the page is reported as having no extractable text; the frontend turns the list into a message (OCR not supported yet).
- Error body: `{"detail": {"code": "...", "message": "..."}}`. Codes: `unsupported_file_type` (415), `file_too_large` (413), `invalid_pdf` (400), `document_not_found` (404). A malformed UUID in the URL gives FastAPI's automatic 422.

### Step 2 — PDF text extraction
- `backend/app/ingestion/pdf_extractor.py`: `extract_pages_from_bytes(data)`, `extract_pages(path)` (wrapper), `PageText` dataclass, `InvalidPdfError`. Rejects unreadable, password-protected and zero-page PDFs.
- Verified (reported): text PDF, scanned-page PDF and fake PDF behave as expected.

### Python version change
- Machine had Python 3.15.2; moved the project to **Python 3.12** (3.12.10 confirmed in the venv) for library compatibility (Sentence Transformers lists support up to 3.14; PyTorch Windows wheels for 3.15 unconfirmed).

### Step 3 — Settings and validation
- `config.py`: `storage_dir` (computed from project root), `max_upload_mb` (default 20), `max_upload_bytes`, `uploads_dir` properties.
- `backend/app/ingestion/validation.py`: `UploadValidationError(code, message)`, `validate_file_type`, `validate_pdf_signature` (`%PDF-`), `validate_size` (`>`, so exactly the limit is allowed).
- Known limitation: checks verify the file is a PDF, not that it is safe (no antivirus scanning).

### Step 4 — File storage
- `backend/app/services/file_storage.py`: `save_pdf` (UUID filename, `"xb"` mode so it never overwrites, guard that the path stays inside the storage folder), `delete_file` (`unlink(missing_ok=True)`), `StoredFile` dataclass.
- Uploaded files live in `storage/uploads/<uuid>.pdf`; the original filename is metadata only.

### Step 5 — Upload endpoint
- `backend/app/api/routes/documents.py` (router), `backend/app/api/schemas.py` (`DocumentResponse`); `python-multipart` added; router included in `main.py`.
- Plain `def` route (blocking work runs in a worker thread); bounded read (`max + 1` bytes); validation order: type → size → signature → open from memory → save.
- **Bug found and fixed:** originally the file was saved, then opened from disk; on Windows, deleting a file PyMuPDF still held open raised `PermissionError` (WinError 32), giving a 500. Fix: **validate before persisting** (open from memory first, save only if valid), so no cleanup is needed.

### Step 6 — Database
- **6a:** PostgreSQL 18.x installed natively on Windows. Database `documind` owned by a dedicated limited user `documind` (least privilege; superuser `postgres` is not used by the app). The first password was weak and appeared in a screenshot, so it was changed.
- **6b:** `sqlalchemy` + `psycopg[binary]`; `database_url` is a required setting read from `backend/.env` (no default, fails fast); `backend/app/database/session.py` (engine, `SessionLocal`, `get_db` dependency) and `models.py` (`Base`, `Document`).
- **6c:** Alembic (`backend/alembic.ini`, `backend/alembic/`); `env.py` reads the URL from our settings and uses `Base.metadata`; migration "create documents table" applied with `python -m alembic upgrade head`. Verified (reported): `documents` and `alembic_version` tables exist.
- **6d:** upload now saves a `Document` row (rolls back and deletes the file if the commit fails); `GET /api/documents` (newest first) and `GET /api/documents/{id}` (404 if missing).
- **Bugs found and fixed:** (1) an old `return` left above the new code made it unreachable (VS Code dimmed it), so no row was saved; (2) `DocumentResponse(...)` was used instead of the `Document(...)` model when calling `db.add`.
- Verified (reported): after fixing, uploads appear in the list, the rows exist in PostgreSQL, and they survive a server restart ("worked fine").

## Files (Milestone 2)
- Backend: `app/ingestion/{pdf_extractor,validation}.py`, `app/services/file_storage.py`, `app/api/{schemas.py,routes/documents.py}`, `app/database/{session,models}.py`, `app/config.py`, `app/main.py`, `alembic/`, `alembic.ini`, `.env.example`, `requirements.txt`
- Local only (git-ignored): `backend/.env`, `storage/` (sample PDFs and uploads), `.venv`

## Decisions and reasons
- Validate in layers, cheapest first; never trust client-supplied filename, content type or contents.
- Validate fully before writing anything to disk or the database.
- PDFs stay on disk; only metadata goes in PostgreSQL (small, fast, queryable; files can move to object storage later because the path is derived from the ID).
- Secrets only in `.env`; `.env.example` holds placeholders. App uses a limited database user.
- Schema changes only through Alembic migrations, committed to Git, read before applying.
- PyMuPDF is dual-licensed (AGPL or commercial); fine for a learning/portfolio project.

## Known issues / notes
- `CLAUDE.md` is kept local and is not backed up in Git; keep a copy elsewhere.
- Commits for Steps 6c and 6d are not confirmed in this log; check `git log` and `git status`. Also confirm `main.py` CORS allows `GET` and `POST`.
- `GET /api/documents/{id}/pages` is not implemented yet.
- `original_filename` has no length limit enforced in the API; consider truncating.
- Early test uploads from before the database may remain in `storage/uploads/` without records.
- No Pytest tests yet (Step 8); CI checkpoint planned at the end of Milestone 3.
- Frontend starter styles not reviewed; linting not run explicitly.

## Next step (not started)
- **Milestone 2, Step 7:** frontend upload page and document list (call `POST /api/documents` and `GET /api/documents` from React, show status and the "no extractable text on page N" warning, handle errors).