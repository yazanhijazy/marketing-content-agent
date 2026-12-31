# مِداد — Assignment 03
Local single-user bilingual campaign editor. Synthetic examples only. See REQUIREMENTS.md, PLAN.md and RESULTS.md.

## Setup (PowerShell, Python 3.11, Ollama running)
```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
ollama pull qwen3:1.7b
ollama pull moondream
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python vision_test.py
.\.venv\Scripts\python seed.py
.\.venv\Scripts\python app.py
```
Open http://127.0.0.1:5053. On this machine dependencies are also installed under .deps2. For a restart use `$env:PYTHONPATH='.deps2'; python app.py`. Set optional environment variables in the shell per .env.example before starting. No dotenv loader or API key. Use installed local models only. The seed skips existing demos. Run once at a time. Calls are synchronous and can take minutes on CPU. Each request to Ollama has a 180 s socket timeout. No automatic retry. Check the log and retry manually after failure.

## Flow
```mermaid
flowchart LR
 UI[Browser] --> API[Flask loopback]
 API --> V[Optional permitted image / Moondream]
 V --> H[Unverified observations for reviewer only]
 API --> A[Qwen analysis of brief]
 A --> B[Arabic and English JSON]
 B --> C[Qwen review]
 C --> D[(SQLite drafts)]
 D --> E[Human checklist]
 E --> F[Approved local download]
 D --> G[Edit or AI revision]
 G --> C
```
No publisher or external model tools. The image is decoded, resized and passed locally without saving the original in the database. Visual observations may be wrong. Verify them against the brief. No generated visuals. Usage records exclude raw prompts. Drafts and briefs persist unencrypted in studio.db. This folder is under OneDrive and may sync according to your settings. Only use synthetic or authorized non-sensitive data. Loopback, trusted host checks and a per-process same-origin write token protect the local UI. Anyone with access to the local server can read data and act as reviewer. No multi-user authentication. Injection filters are partial. Never treat model review as approval.

## Review bundle
See REVIEW_AR.md for current UI evidence and limitations. The four files in exports/ came from approved demo1 v5 and demo2 v2. The separate image campaign is pending. Historical results below and in RESULTS.md are retained. Product facts now come directly from brief.product. Visual observations stay in asset.observations and are excluded from text model inputs. The local pen guard rejects mentions of common pen terms in copy if absent from the product description. This conservative word check can reject neutral mentions and cannot establish whether a product description itself is true.

## API
Read GET / for the UI and meta[name=token]. Send X-Studio with its content and application/json for POST. GET /state returns samples, checks in required order, all versions newest first and last 100 model calls. All times UTC.
- POST /campaign accepts {brief, image?, permission?}. Use a samples.json object as brief. Each string 1–600 characters. Both languages fixed. Optional image is raw base64 PNG/JPEG ≤2 MB, ≤12 MP with permission true. Returns 201 {id}.
- POST /campaign/{id}/{action} always needs version (latest integer). regenerate uses original brief. revise needs note. edit needs copy with ar and en, each containing caption, description, headline1, headline2, cta and plan with day1 through day7. Each leaf is a nonempty string ≤1200 characters. New versions start pending. approve needs confirm true and checks equal to the full ordered checklist. Returns 200 {id}.
- GET /export/{id}/{version}.txt or .json downloads only latest approved version. Draft preview remains available in /state.
- 400 invalid input, 403 permission/token/approval, 404 missing record, 409 version conflict, 413 too large, 502 inference or schema failure. Refresh after conflicts.

## Demo outline (4 min, live presentation pending)
0–1 min show both sample briefs and image test. 1–2 compare bilingual previews and seven days across platforms. 2–3 inspect review and previous version, explain edits and show failed inference in log. 3–4 demonstrate checklist and export using a separate test database after actual human review, then show tests. Never publish.
