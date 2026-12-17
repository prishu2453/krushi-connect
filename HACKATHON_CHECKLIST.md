# BharatGen Embeddathon 2026 — Submission checklist

Checked against the official event and submission pages on 17 December 2026.

## Rules and deliverables

- The team lead submits once with a public GitHub repository link. The repository must open for judges without signing in.
- Required README contents: what the product does and for whom, how to run it, every model call, evaluation, languages tested, and credits.
- `.env.example` should contain variable names only; `.gitignore` must exclude `.env`. Never publish the team API key.
- Param 2 Embedding is the only runtime AI model. No LLM, second embedding model, or reranker may run in the product.
- Judging considers usefulness in India, end-to-end operation, result quality, and clarity. A live demo is optional but should open in a private browser session.
- The uploaded problem statement and the official event page state that event API access ends at 6 pm IST on 17 December. The current submission page says the entry form closes at 9 pm IST. These pages conflict; do not assume the API extension follows the submission-form extension. Verify the team-specific portal/email and submit as early as possible.

## Krushi Connect review status

- **Runtime model rule:** Code review shows Param 2 is the only runtime AI model; retrieval ranking and scope rules are deterministic.
- **Model-call disclosure:** README documents one Param 2 call per query and one per newly indexed passage.
- **Corpus:** Six official records and 28 passages, with Union / Central sources and one Haryana State source. This is a pilot, not nationwide coverage.
- **Evaluation:** 10/10 expected-source top-1 on a small curated set. The 23-language run is one PM-KISAN question per language. Six unsupported examples are intercepted by hard-coded scope rules; this does not measure general negative-retrieval accuracy.
- **Clean start:** A fresh checkout starts with no local database. Run `scripts/seed_corpus.py` after configuring the team-issued Param 2 credentials and starting the API, then run `scripts/audit_records.py`.
- **Public repository:** No Git metadata or public GitHub URL is present in this workspace. A public repository link is required by the submission page; the local ZIP is not a substitute.
- **Team form:** Team lead, team/member names, contact information, event API key, registration IDs, team background, participation mode, age declaration, and the originality/model-use declaration must be completed by the registered team lead.

## Before submission

1. Publish the reviewed code to a public GitHub repository and verify judge access in a private browser session.
2. Keep `.env`, API keys, local databases, and private user files out of that repository.
3. Configure the clean-start seeding steps and verify a new checkout displays the pilot corpus.
4. Provide the required team details and the event-only API key through the official form, never in the public repo.
5. Confirm deadline/API-key timing in the registered portal or team email because the public pages conflict.
