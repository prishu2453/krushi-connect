# Krushi Connect bug report

## Fixed in this pass

| ID | Severity | Expected / actual | Root cause | Fix | Retest |
|---|---|---|---|---|---|
| BUG-01 | Medium | Brand should be Krushi Connect; sign-in still showed the old GR SUTRA name | Incomplete rename | Updated screen, metadata, icon initials and footer | Source scan passed; browser smoke is pending after rebuild |
| BUG-02 | Medium | Help should open product guidance; it did nothing | No click handler or Help view | Added Help view and handler | Clicked; heading and help copy verified |
| BUG-03 | Medium | Filters button should respond; it did nothing | Placeholder control | Implemented reset of all active filters | Handler/source regression checked |
| BUG-04 | Low | Sort button implied a menu but did nothing | Placeholder control | Replaced with “Sorted by relevance” text | Result view not available in empty corpus |
| BUG-05 | High | Whitespace query caused avoidable API validation failure | No client-side trim/empty guard | UI now shows a prompt; API rejects whitespace with 422 | Browser and API checks passed |
| BUG-06 | Medium | Citation could report success when clipboard was unavailable | Optional clipboard call followed by unconditional success | Added capability check and truthful error state | Code path checked; successful copy blocked by empty corpus |
| BUG-07 | High | Duplicate document ID could silently replace an existing record | `INSERT OR REPLACE` and passage deletion | Reject duplicates with HTTP 409 | Duplicate import returned 409; original remained |
| BUG-08 | High | “Verified” relationship could cite unrelated text/page | Validation checked only nonempty evidence | Require evidence substring on the cited extracted page | Valid evidence passed; invented evidence rejected |
| BUG-09 | Medium | Arbitrary URL scheme could be stored for a source link | URL scheme not checked | Restrict source URLs to HTTP(S) | `javascript:` URL rejected |
| BUG-10 | Medium | Any website could call the local API cross-origin | Wildcard CORS | Allow only local dev origins | Untrusted Origin received no ACAO header |
| BUG-11 | Medium | State/UT records could use an unknown region code | Code presence checked, code validity omitted | Validate against known India region codes | Invalid code returned 400 |
| BUG-12 | Low | Param 2 error body was passed to browser | Raw upstream error detail exposed | Return generic client message | Source check and app regression passed |
| BUG-13 | High | `npm run api` reload worker failed to import ARM-only Python extension under the shell architecture | Reload child inherited x86 architecture | Removed reload subprocess and added a platform-aware launch script that selects native ARM Python on Apple Silicon and uses normal Python elsewhere | `npm run api` and `/api/status` verified |

## Remaining known issues

- No real official document has been indexed in the production DB. Search returns insufficient evidence, correctly.
- Authentication and authorization are not implemented; only a demo sign-in screen exists. Do not expose the write API publicly.
- Scanned-PDF OCR, classification, user accounts, query history/favorites, pagination and settings are not implemented.
- Successful citation copy and PDF page verification require a real search result, unavailable with the empty corpus.
- No automated test was performed against Firefox or WebKit; mobile/tablet layouts and assistive technology need dedicated review.
- Dependency vulnerability scans, rate-limit testing and external source-link availability checks were not run.
