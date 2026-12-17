# Krushi Connect security report

## Checks performed

- API key remains in server `.env`; file mode is `0600`; `.env` is ignored by Git and is not included in the submission archive.
- Frontend source uses same-origin `/api` calls; no credential is placed in browser code.
- CORS now permits only `localhost:5173` and `127.0.0.1:5173`; untrusted Origin response has no allow-origin header.
- FastAPI write API is bound to loopback by the launch script.
- SQL statements use parameters for user values; injection strings are not concatenated into SQL.
- Document links accept only HTTP(S) schemes; `javascript:` was rejected.
- PDF intake enforces a 25 MB cap and PDF header; invalid PDF was safely rejected. It extracts text locally and marks empty/scanned pages unavailable; OCR is not claimed.
- Relationship verification requires exact evidence text to appear on the selected source page.
- Param 2 upstream failures return generic UI-safe messages, not raw upstream response bodies.

## Limits / unresolved risks

- Authentication and authorization are not implemented. If the API becomes network-accessible, import, indexing and relationship-writing routes are unauthenticated. Keep it local until access control exists.
- No rate limiting or request quotas are implemented.
- `npm audit`, `pip-audit`, dependency SBOM and penetration testing were not run.
- File parser resource-exhaustion/fuzz testing, CSRF review for a future authenticated deployment, XSS scanning and browser-origin matrix were not performed.
- External government URLs were not opened or probed in this security pass.

This is a defensive local review, not a security certification.

## Clean-room review (17 Dec 2026)

- `.env` and `.env.*` are ignored, with `.env.example` explicitly allowed. The example contains placeholders and safe defaults only.
- Local SQLite files (`*.sqlite3`, `*.sqlite`, `*.db`) and generated dependency/build directories are ignored.
- The project directory has no Git metadata, so this review cannot determine whether any secret or local database was previously tracked. A local `.env` exists; its contents were not printed or added to the submission bundle.
- Repository text scanning found a credential-shaped value in the local `.env`; no value is reproduced here. Rotate the previously pasted API credential before submission and use the replacement only in local environment configuration.
- Clean install uses `npm ci` with the lockfile and a new Python virtual environment. Param 2 calls require the official endpoint settings and a valid team credential; no secret is bundled.
- This is an application-level scan, not a formal credential-history or provider-side key revocation audit.
