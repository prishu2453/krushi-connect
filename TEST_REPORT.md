# Krushi Connect test report

**Run date:** 17 December 2026 (Asia/Kolkata)  
**Scope:** existing local app, UI smoke, isolated FastAPI + SQLite checks, configured live Param 2 request checks, production build and restart. Test documents were created only in a temporary database and removed with that database. The normal app database remained at 0 documents / 0 passages.

## Results

| Area | Result |
|---|---|
| Pages discovered | 9 rendered views: Overview, Ask SUTRA AI, Documents, Timeline, Verify, Compare, Evaluation, Sign in, Help |
| Pages smoke-tested in Chromium | 9/9 loaded; navigation and visible headings checked |
| Interactive controls | All page navigation, Help, blank-search feedback, logo semantics, search accessible label and document intake entry were inspected; not every conditional result control can be exercised with an empty corpus |
| API routes | 9 route paths discovered; status, search, import, PDF intake, documents, relationships, comparison and embedding indexing exercised across current/prior isolated runs |
| Isolated API/database scenarios | 18 checks passed: status, blank search, import/pages, duplicate, second/multipage import, list, compare, same-ID error, verified relation, bad evidence, unverified relation, relationship list, bad region, unsafe URL, invalid PDF, including supported/unsupported paper-language filter checks and isolation confirmation |
| Live Param 2 prompts | Marathi, English, Hindi, Kannada, Gujarati, Bengali, Roman-script Marathi and mixed English/Marathi accepted at configured 2048 dimensions. An English query first matched a temporary fixture; it was retried against an empty DB and returned zero results as expected. |
| Farmer access UI | Marathi, Hindi and English display options; 24 paper-language choices; farm-topic shortcuts; collapsed advanced filters; 390px viewport checked |
| Browser console | No current error entries after reload; Vite cold start was about 106 s and the first root response 12.1 s, then 72 ms warm |
| Production build | `npm run build` passed; 55 modules transformed; output 264.96 kB JS (81.63 kB gzip) and 26.46 kB CSS (6.62 kB gzip) |
| Python syntax | `python3 -m py_compile backend/main.py` passed |
| Production DB | 0 documents, 0 passages, 0 verified relationships after tests |

## Defects fixed

- Updated inconsistent sign-in branding and completed Krushi Connect / SUTRA AI identity in app metadata and footer.
- Made logo navigation and Help work. Implemented Help view.
- Replaced the inert Filters control with a reset action and the inert result-sort button with a truthful relevance label.
- Rejected blank/whitespace searches in the UI and API.
- Made citation-copy errors truthful when Clipboard API is unavailable.
- Restricted CORS to local development origins and bound the dev servers to loopback.
- Prevented duplicate document IDs from replacing existing data; validated state/UT codes and source URL schemes.
- Verified “Verified” relationship evidence against the extracted passage on the cited source page and rejected self-links/invalid status values.
- Sanitized user-facing Param 2 API failure details.

## Final status

No reproducible critical or high-severity defect remains in the tested paths. The product is **not ready to claim nationwide coverage or retrieval quality**: the real corpus is empty, retrieval metrics cannot be measured, and authentication/OCR/classification remain absent. See `FEATURE_INVENTORY.md`, `BUG_REPORT.md` and the remaining-scope sections in the other reports.
