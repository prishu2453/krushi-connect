# Krushi Connect feature inventory

Inventory from the current React UI and FastAPI source. Status describes the implemented product, not the longer wish list in the QA prompt.

## Pages and views

| ID | Page / view | Status | Test evidence |
|---|---|---|---|
| UI-01 | Overview / workspace home | Implemented | Chromium page smoke; indexed corpus shown as 0 |
| UI-02 | Ask SUTRA AI search and result list | Implemented | Empty query validation; Param 2 tested through API |
| UI-03 | Document explorer and upload intake | Implemented | Empty state; PDF extraction/upload flow smoke-tested with local fixture |
| UI-04 | SUTRA Timeline | Implemented | Empty state loaded; relationship API tested with isolated DB fixtures |
| UI-05 | SUTRA Verify | Implemented | Empty state loaded; cited result path unavailable without indexed records |
| UI-06 | Document comparison | Implemented | Empty state loaded; compare API tested with isolated DB fixtures |
| UI-07 | Evaluation dashboard | Implemented | Empty benchmark state loaded; no fabricated metrics shown |
| UI-08 | Sign-in/demo screen | Demo only | Loaded; no authentication provider exists |
| UI-09 | Help/about prototype | Implemented | Loaded and Help navigation verified |
| UI-10 | Error/fallback page | Not implemented | API errors render inline; no dedicated route-level error page |
| UI-11 | Direct URL routes / browser history routing | Not implemented | App uses in-memory page state; all views share `/` |

## Search, filters, content and navigation

| ID | Feature | Status | Test evidence / limitation |
|---|---|---|---|
| FE-01 | Sidebar navigation across seven workspace entries | Implemented | Each entry loaded in Chromium |
| FE-02 | Krushi Connect logo returns to Overview | Implemented | Accessible button added; click target verified in DOM |
| FE-03 | Help button opens Help view | Implemented | Clicked and page content checked |
| FE-04 | Sign in button and demo continuation | Demo only | Screen explains auth is disconnected |
| FE-05 | Search by query text | Implemented | Empty input validation; real Param 2 API prompts accepted |
| FE-06 | Government-paper language selector (22 scheduled languages + English) | Implemented | All 24 options including Any language inspected; eight live Param 2 prompts tested |
| FE-07 | Jurisdiction filter: Union / State / UT | Implemented | Selector present; backend region validation exercised |
| FE-08 | State / UT code selector | Implemented | Region code server validation tested; full matrix not exhaustively clicked |
| FE-09 | Department filter | Implemented | Selector present; query filter is parameterized |
| FE-10 | Publication date range | Implemented | Date controls present; boundary matrix not exhaustively tested |
| FE-11 | Reset filters | Implemented | Handler resets language, department, jurisdiction and dates |
| FE-12 | Result ordering | Implemented | Relevance sort is deterministic; inert sort button replaced by a label |
| FE-13 | Result citation copy | Implemented | Clipboard failure now reports error; cannot exercise successful copy without a result |
| FE-14 | Verify a search result / page | Implemented | No real result exists in current corpus; workflow code inspected |
| FE-15 | Open original PDF / source link | Implemented | Links render for a result; no corpus result to exercise in browser |
| FE-16 | Document intake: choose PDF, extract text, review pages | Implemented | Local PDF fixture; OCR is not available |
| FE-17 | Document metadata form and save as Unverified | Implemented | Backend import tested on isolated DB; production DB left untouched |
| FE-18 | Param 2 passage indexing | Implemented | Live indexing was tested in earlier isolated QA run; 2048 dimensions |
| FE-19 | Timeline relationships and verification state | Implemented | Verified/unverified relationship API paths tested with temporary records |
| FE-20 | Compare two extracted documents | Implemented | Add/modify/delete diff API path tested with temporary records |
| FE-21 | Evaluation metrics | Empty-state only | No benchmark data; metrics display “Not measured” |
| FE-22 | Search history / saved queries | Not implemented | No control or persistence exists |
| FE-23 | Favorites / bookmarks / share | Not implemented | No control or persistence exists |
| FE-24 | Classification / categories | Not implemented | No classifier or manual category workflow exists |
| FE-25 | Pagination / load more / document sorting | Not implemented | Current response is capped at 10 results; document explorer lists all rows |
| FE-26 | Settings / theme controls | Not implemented | No settings surface exists |
| FE-27 | Authentication / authorization | Not implemented | Sign-in is a demo screen only; write API endpoints have no user auth |
| FE-28 | OCR for scanned PDFs | Not implemented | Scanned or empty pages are marked unavailable, never called OCR |
| FE-29 | App-wide tagline and favicon | Implemented | Metadata/favicon and footer use Krushi Connect / SUTRA AI / Param 2 identity |
| FE-30 | Mobile menu | Implemented | Buttons have accessible labels; 390px viewport checked |
| FE-31 | Farmer-first homepage with loan, insurance, crop-loss and seed/fertiliser shortcuts | Implemented | Marathi/Hindi/English UI and mobile layout smoke-checked |
| FE-32 | Government-paper language picker | Implemented | Any language + 22 scheduled languages and English, labeled in native script plus English |

## Backend, storage and AI integration

| ID | Feature | Status | Evidence |
|---|---|---|---|
| BE-01 | GET `/api/status` | Tested | Runtime reports configured, 0 documents, 0 passages |
| BE-02 | POST `/api/search` | Tested | Blank query rejected; Param 2 semantic mode exercised |
| BE-03 | POST `/api/documents/import` | Tested | Valid import, duplicate, bad region and unsafe URL cases |
| BE-04 | POST `/api/documents/import-pdf` | Tested | Invalid PDF safely rejected; valid extraction fixture tested earlier |
| BE-05 | POST `/api/embeddings/index/{document_id}` | Tested previously | Live Param 2 indexing in isolated fixture workflow |
| BE-06 | GET `/api/documents` | Tested | Empty production list and isolated fixture list |
| BE-07 | POST `/api/relationships` | Tested | Valid verified/unverified; unsupported evidence rejected |
| BE-08 | GET `/api/relationships` | Tested | Isolated relationship list |
| BE-09 | POST `/api/compare` | Tested | Different documents; same ID rejected |
| BE-10 | Search result-language filter | Tested | Supported language enforced and document language filter applied |
| DB-01 | `documents` table | Tested | Insert, duplicate protection, list, jurisdiction validation |
| DB-02 | `passages` table | Tested | Page/chunk creation and page-specific evidence check |
| DB-03 | `relationships` table | Tested | Insert and list; only temporary test database used |
| AI-01 | BharatGen Param 2 Embedding endpoint | Live tested | Eight prompt-language examples accepted with 2048-D response configuration |
| AI-02 | Cross-language retrieval quality | Blocked | No real indexed official corpus, so relevance/recall cannot be measured |
| AI-03 | 256/512/1024 dimension selection | Blocked | Current official request config is 2048; no dimension-selection schema was verified |
