# DocuMind AI — Project Progress

## Current position
- **Milestone:** 2 — PDF upload and document ingestion
- **Last completed step:** Milestone 2, Step 3 — settings and upload validation checks
- **Status:** Milestone 1 complete. Milestone 2 in progress (design, PDF text extraction and validation done; no upload endpoint yet).

## Milestone 1 — Project foundation (complete)
- Windows + VS Code environment verified; project root `C:\Users\vvinodan\projects\DocuMindAI`; Git repo pushed to a private GitHub repository (`Vishnu-vkn/DocuMindAI`).
- Backend: virtual environment, FastAPI + Uvicorn, `GET /health`, CORS (explicit origin, GET only), environment-based settings (`pydantic-settings`), `.env.example`.
- Frontend: React + TypeScript + Vite (ESLint, no Vite DevTools), Axios client in `src/services/api.ts`, `App.tsx` showing backend status.
- Verified (reported by learner): both servers run, frontend shows `Backend status: ok`, first CORS failure observed and fixed.
- Learner explained the setup back (venv vs `node_modules`, start/stop steps, page-load trace, `.env` vs `.env.example`).

## Milestone 2 — PDF upload and ingestion (in progress)

### Plan (revised)
1. Design the upload API (done)
2. Extract text per page with PyMuPDF (done)
3. Settings and validation checks (done)
4. Save files safely and build `POST /api/documents` (next)
5. Document records and status (database choice to be discussed first)
6. Frontend upload UI and document list
7. Tests and error handling

### Step 1 — API design (decisions)
- Endpoints under `/api/documents`: `POST` (upload, multipart field `file`), `GET` (list), `GET /{id}`, `GET /{id}/pages` (extracted text per page).
- Document record: `id` (UUID), `original_filename`, `size_bytes`, `page_count`, `status` (`processing`/`ready`/`failed`), `created_at`, `pages_without_text`.
- Page numbers are 1-based. A scanned (no-text) page is a **warning, not an error**: the upload succeeds, the page gets `has_text: false`, and the frontend shows a "no extractable text (OCR not supported yet)" message.
- Error body shape: `{"detail": {"code": "...", "message": "..."}}`. Codes: `unsupported_file_type` (415), `file_too_large` (413), `invalid_pdf` (400); not found is 404.
- Storage: `storage/<uuid>.pdf`; the uploaded filename is never used as a path.

### Step 2 — PDF text extraction
- `backend/app/ingestion/pdf_extractor.py`: `extract_pages(pdf_path) -> list[PageText]`, `PageText` dataclass (`page_number`, `text`, `has_text`), `InvalidPdfError`. Rejects unreadable, password-protected and zero-page PDFs.
- PyMuPDF added to `requirements.txt` (pinned).
- Verified (reported): text PDF and a scanned-page PDF gave the expected results; `fake.pdf` raised `InvalidPdfError` with the PyMuPDF error chained.

### Python version change
- Learner's machine had Python 3.15.2. Sentence Transformers officially lists support up to 3.14, and Windows wheels for PyTorch on 3.15 could not be confirmed, so the project moved to **Python 3.12** (installed alongside 3.15, venv recreated with `py -3.12 -m venv .venv`, dependencies rebuilt from `requirements.txt`). Exact 3.12 patch version not recorded.

### Step 3 — Settings and validation
- `config.py`: `storage_dir` (computed from the project root, not the working directory), `max_upload_mb` (default 20) and a `max_upload_bytes` property.
- `backend/app/ingestion/validation.py`: `UploadValidationError(code, message)`, `validate_file_type`, `validate_pdf_signature` (`%PDF-` magic bytes), `validate_size` (`>` so exactly the limit is allowed).
- Debugging lesson: functions accidentally indented inside the class were not importable; fixed by dedenting.
- Verified (reported): REPL checks for valid and invalid names, content types, signatures and size boundaries.
- Known limitation: these checks verify the file is a PDF, not that it is safe (no antivirus scanning).

## Files added/changed since Milestone 1
- `backend/app/ingestion/pdf_extractor.py`, `backend/app/ingestion/validation.py`
- `backend/app/config.py` (storage and upload settings), `backend/.env.example`, `backend/requirements.txt` (pymupdf)
- Local sample PDFs in `storage/samples/` (git-ignored; not committed)

## Decisions and reasons
- Validate in layers, cheapest first; never trust client-supplied filename, content type or contents.
- Keep PDF extraction and validation free of FastAPI code so they can be tested alone.
- Use `python -m pip`, pinned direct dependencies, and a venv rebuilt from `requirements.txt`.
- Python 3.12 chosen for library compatibility (see above).
- PyMuPDF is dual-licensed (AGPL or commercial); acceptable for a learning/portfolio project, check before commercial use.

## Known issues / notes
- `CLAUDE.md` is kept local and is not backed up in Git; keep a copy elsewhere.
- Commits for Milestone 2 Steps 2 and 3 have not been confirmed in this log; check `git log` and `git status`.
- No Pytest tests yet for extraction/validation (planned for Milestone 2, Step 7); CI checkpoint still planned at the end of Milestone 3.
- Starter styles in the frontend (`index.css`, `App.css`) not reviewed; linting not run explicitly.

## Next step (not started)
- **Milestone 2, Step 4:** install `python-multipart`, save validated uploads as `storage/<uuid>.pdf`, and add `POST /api/documents`.