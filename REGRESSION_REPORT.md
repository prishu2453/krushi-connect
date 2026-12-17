# Krushi Connect regression report

## Final regression run

1. `python3 -m py_compile backend/main.py` — PASS.
2. `npm run build` — PASS (55 modules, production bundle created).
3. Fresh backend process via `npm run api` and the platform-aware runner on `127.0.0.1:8000` — PASS; `/api/status` reports configured Param 2 and a clean 0-document corpus.
4. Fresh frontend process on `127.0.0.1:5173` — PASS; homepage served with Krushi Connect title.
5. Blank search via browser and API — PASS; visible guidance and HTTP 422.
6. Chromium smoke for Overview, Ask SUTRA AI, Documents, Timeline, Verify, Compare, Evaluation, Sign in and Help — PASS.
7. Browser error console — no error entries observed.
8. Isolated API/SQLite operations (18 checks) — PASS; tests did not add records to production DB.
9. CORS allowlist, duplicate record protection, URL scheme, region code and relationship evidence checks — PASS.
10. Farmer homepage language menu (Any + all 22 scheduled languages + English), Marathi/Hindi/English UI selector, farm-topic shortcuts and advanced-filter disclosure — PASS. Mobile viewport set to 390px with no horizontal overflow.
11. Live Param 2 examples in eight prompt languages — PASS for embedding acceptance at configured 2048 dimensions. English was rechecked against an empty DB and returned no results.
11. Branding scan — Krushi Connect appears in the active UI and package metadata; the old GR SUTRA product label has been removed from the user-facing app.

## Not covered by this regression

- Firefox/WebKit, mobile/tablet breakpoints, keyboard-only and screen-reader review.
- Actual search relevance, cross-language retrieval metrics, citation verification and source PDF loading; no official documents are in the production DB.
- Full CRUD does not exist: deletion/update endpoints are absent. Favorites, classification, settings, authentication, history and pagination are not implemented.
- Dependency audits, concurrency/performance load, upstream error/timeout/rate-limit simulation and challenge of multiple PDFs.
