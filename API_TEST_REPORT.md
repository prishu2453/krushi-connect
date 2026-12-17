# API test report

Latest isolated smoke run: `python3 qa/run_api_smoke.py`. It starts the API on a temporary port with a temporary SQLite database, disables the Param 2 key for the keyword-only fixture, and does not touch the production database.

All 12 current contract checks passed:

| Check | Result |
|---|---|
| Empty API/database startup | PASS |
| Reject old/incomplete import schema | PASS |
| Import valid strict-schema record | PASS |
| Duplicate document ID | PASS |
| Verified record missing verified date | PASS |
| Union jurisdiction with state code | PASS |
| Non-HTTPS source URL | PASS |
| Document listing includes jurisdiction and conditions | PASS |
| Status includes audit and current coverage | PASS |
| Weather example returns insufficient evidence and coverage | PASS |
| Matching keyword query returns its source passage | PASS |
| Blank query rejected | PASS |

Separate live retrieval runs used the configured Param 2 service: 10/10 curated positive top-1, 6/6 listed scope-rule cases intercepted, and a separate one-query-per-language PM-KISAN smoke check at 23/23 top-1. The six negative cases are exact deterministic-guard checks, not evidence of general negative-query accuracy. See `evaluation/README.md` and the checked-in JSON outputs.

Earlier isolated route checks covered PDF extraction, passage indexing, relationship evidence, comparison, and additional validation cases. Those mechanics tests used temporary fixture data; they are not relevance evidence and are not counted in the current 12-check result.
