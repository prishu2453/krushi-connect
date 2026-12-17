# Krushi Connect — Farmer support search across official government records

**Search public decisions in your language. Check the source before you rely on it.**

Powered by SUTRA AI using BharatGen Param 2 Embedding. The farmer-first home offers quick paths for crop loans, insurance, crop loss and seeds/fertiliser. Search papers in any language, or select any of India’s 22 scheduled languages plus English. The interface language menu lists all 22 Scheduled languages plus English. Core interface copy is available in Marathi, Hindi and English; some detailed screens remain in English. Other selections retain English interface text while allowing that language to be selected for search. No runtime translation service is used.

Krushi Connect is an evidence-first search prototype that helps Indian farmers find official government support records. Its planned scope includes Union Government records, State Government orders and resolutions, and Union Territory records. The local pilot corpus contains **6 official records and 28 indexed passages**, including Union sources and one explicitly Haryana-scoped source. India-wide jurisdiction and language filters are implemented, but nationwide content coverage is not established.

## India-wide scope and languages

The initial project scope was a Maharashtra GR pilot. The product now models a national, jurisdiction-aware collection: Union, 28 States and 8 Union Territories. No Maharashtra-specific records are currently indexed; the present state-level pilot source is Haryana. State and Union sources are decentralized, so records must be gathered, licensed/attributed where needed, extracted, and source-checked individually before they can be searched.

The document-language filter covers Param 2 Embedding's documented 22 Scheduled Indian languages plus English: Assamese, Bengali, Bodo, Dogri, Gujarati, Hindi, Kannada, Kashmiri, Konkani, Maithili, Malayalam, Manipuri, Marathi, Nepali, Odia, Punjabi, Sanskrit, Santali, Sindhi, Tamil, Telugu and Urdu. The interface menu lists all 23 options, but core interface copy is available in Marathi, Hindi and English, while some detailed screens remain in English. The remaining selections keep English UI text and set the selected language for search; they are not full UI translations. A separate smoke run tried one PM-KISAN question in each of the 23 query languages against the English/Hindi seed records: the expected source ranked first and appeared in the top three in 23/23, including 21/21 cross-language cases. Query translations are draft and not independently reviewed by native speakers. This narrow result does not certify language quality on other topics or documents, or support every Indian language and dialect.

Official discovery sources include [eGazette of India](https://egazette.gov.in/), which provides Central and State Gazettes, [India Code](https://www.indiacode.nic.in/), which provides Central Acts and subordinate legislation, and the [Maharashtra GR portal](https://gr.maharashtra.gov.in/1145/Government-Resolutions/). These are entry points, not evidence that Krushi Connect has indexed their contents. Each State/UT may also require its own official department repository.

## Features implemented

- Responsive overview and natural-language search interface.
- Jurisdiction filters for Union, State and UT, with all Indian States and UTs listed.
- Language selector for the documented Param 2 set.
- Department and date filters.
- Keyword BM25-style retrieval, source page citations and insufficient-evidence output.
- Configured Param 2 REST adapter using the account’s documented endpoint, bearer authentication, request body and response vector path; cosine similarity, dimension validation, timeout/retry handling and latency measurement are implemented.
- SQLite schema with jurisdiction level and state/UT code; migrations preserve the earlier schema.
- Source metadata/page-text import endpoint and extractable-text PDF endpoint. No OCR is run; empty/scanned pages are marked unavailable.
- In-app PDF intake with a text preview, manual metadata/source entry, an explicit Unverified state, and a Param 2 indexing step.
- Explicit relationship storage and verification requirements.
- Deterministic side-by-side text comparison with page references.
- Demo-only sign-in screen. Authentication is not connected; it accepts no credentials and must not be presented as secure account sign-in.
- Honest evaluation dashboard. Unmeasured scores remain blank.

## Competition fit

BharatGen's official [Embeddathon rules](https://bharatgen.com/events/embeddathon/) say products are judged on usefulness to India, end-to-end operation, result quality and clarity. The rules require Param 2 Embedding to be the only runtime AI model. The official [event page](https://bharatgen.com/events/techfest-2026/) describes a 24-hour, submission-driven prototype competition. A nationally relevant product does not require falsely claiming that a national corpus is already indexed.

### Runtime model declaration

**Param 2 Embedding is the only AI model intended at runtime.** No LLM/text generation, other embedding model, AI reranker, AI OCR or translation API is used. Search filters, BM25-style ranking, vector cosine scoring, document comparison and relationship evidence checks are deterministic code.

`param2_embed` in `backend/main.py` is the sole model-call service: one request per query and one request per passage when indexing. The API key is stored in ignored `.env`, server-side only. The account’s code example documents `POST /v1/embeddings`, bearer authorization, model `param2-embedding`, an `input` string, and the `data[0].embedding` vector. A live request returned 2,048 dimensions. The configured dimensions are 2,048; change them only to a documented truncation size if the API request supports truncation.

BharatGen documents output dimensions of 2,048, truncatable to 1,024, 512 or 256, with a 2,048-token input limit. The UI distinguishes 23 tested query languages (22 Scheduled languages plus English) from the core interface copy in Marathi, Hindi and English, with some detailed screens still in English. Other interface choices use an explicit English fallback; no runtime translation service is used. [Official model details](https://bharatgen.com/models/text/param-2-embedding/).

## Architecture

```text
React + TypeScript / Vite
          │ /api proxy
          ▼
FastAPI ── SQLite (documents, page passages, relationships)
   │                  ├─ deterministic keyword retrieval
   │                  └─ cosine similarity over Param 2 vectors
   └─ Param 2 REST adapter (configured; API key remains server-side)
```

SQLite and in-memory vector scoring keep the prototype runnable locally. A full public corpus will need PostgreSQL/pgvector, object storage, robust ingestion jobs, source change monitoring and review workflows.

## Deploy a live demo on Render

Live demo: https://krushi-connect.onrender.com/. The root `render.yaml` defines a free, read-only web service that serves the built website and FastAPI from one URL. `deploy/start_render.sh` starts the API and seeds the six verified pilot records from `data/seed_corpus.json` on each fresh instance. If Param 2 credentials are absent, the live demo currently runs in keyword-only mode; add a rotated, valid team key and the team-issued endpoint settings under Render Environment settings to enable Param 2 hybrid search. Never put that key in GitHub or chat.

The free service has an ephemeral filesystem and may spin down when idle. Its SQLite data is recreated from the seed corpus at startup; new uploads are disabled on the public demo. Cold starts can take around a minute. The service limits the public demo to 100 searches per running instance per 24-hour window. This is a hackathon demo configuration, not durable production hosting.

To deploy, open Render, create a Blueprint, select `prishu2453/krushi-connect` on branch `main`, and use the root `render.yaml`. Confirm that the plan shown is Free before creating the service.

## Run from a clean checkout

Krushi Connect is an official-record search pilot, not a complete all-India service. Its current seed set has six records from Union sources and Haryana State sources. It supports 23 tested query languages (the 22 Scheduled languages plus English); the interface menu offers all 23 options, with core interface copy in Marathi, Hindi and English. Some detailed screens remain in English, and other interface selections use English fallback; query-language choices remain available for all 23. The per-language tests are retrieval smoke checks, not quality certification.

Requirements: Node.js 20+, Python 3.10+. From the repository root, run:

```bash
npm ci
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Copy the team-issued Param 2 API settings into `.env` before starting the backend. Do not commit or share the key. Start the API in one terminal:

```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```

In a second terminal, seed the local collection and audit it. A clean checkout has no database; the seed command imports the six checked records and calls Param 2 for passages that have no stored vectors.

```bash
source .venv/bin/activate
python3 scripts/seed_corpus.py
python3 scripts/audit_records.py
```

Start the website in another terminal:

```bash
npm run dev
```

The committed `.env.example` contains variable names with blank values only. Fill the settings issued to your team in the ignored `.env` file. Search uses Param 2 embeddings with deterministic keyword/hybrid retrieval only. There is no runtime LLM answer generation, summarization, or neural reranking. Open `http://localhost:5173/`. Production build: `npm run build`.

## Import records

Open **Documents → Upload PDF** to select a public PDF (maximum 25 MB). The app extracts text locally and previews it. Enter the metadata and official source URLs from the source record, then select **Save as unverified and index with Param 2**. The extracted passages are sent to the configured BharatGen API for embeddings; the original PDF is not retained by this upload endpoint. Scanned pages are marked unavailable and are not OCRed. Do not upload confidential or personal records.

The metadata form intentionally leaves every imported record **Unverified**. A person must check its GR identifier, department, dates, source and PDF before changing verification state through a reviewed data workflow.

`POST /api/documents/import` accepts verified source metadata and page-numbered extracted text. Supply `scheme_name`, `source_name`, nested `jurisdiction` (`level` and `region_code`, null for Union), HTTPS `source_url`, `verified_date` (null until checked), `applicable_conditions` (exact source-backed statements or an empty list), and page-numbered `passages[].passage_text`. Unknown publication dates must remain null. Example structure, with intentionally non-real placeholder values:

```json
{
  "document_id": "verified-source-id",
  "gr_number": "source-verified identifier",
  "title": "source-verified title",
  "department": "source-verified department",
  "publication_date": "YYYY-MM-DD",
  "document_type": "Government Order",
  "language": "Marathi",
  "scheme_name": "Source-verified scheme name",
  "source_name": "Source-verified official portal or issuer",
  "jurisdiction": {"level": "state", "region_code": "MH"},
  "verified_date": null,
  "applicable_conditions": [],
  "original_pdf_url": "https://official-source/document.pdf",
  "source_url": "https://official-source/record",
  "data_source": "Name of official repository",
  "verification_status": "Verified",
  "passages": [{"page_number": 1, "section": null, "passage_text": "Extracted source text", "extraction_status": "text_extracted"}]
}
```

For Union records, set `jurisdiction.level` to `union` and `jurisdiction.region_code` to null. Use `data/record_template.json` as the copyable ingestion template. The importer rejects unknown fields, non-HTTPS source URLs and malformed jurisdiction metadata. `scripts/audit_records.py` reports missing verified dates, jurisdiction or HTTPS source URLs without exposing credential values. `POST /api/documents/import-pdf` extracts text, but does not infer metadata or run OCR. `/api/status` reports actual document and jurisdiction counts.

## Search and evidence rules

- Keyword search works without the model; it cannot reliably retrieve semantically equivalent text across languages.
- Search fuses cosine similarity with keyword relevance when the API is configured and passage vectors have been indexed. Similarity is not a legal correctness score.
- Search returns exact extracted passages and their source page. Every result card highlights its jurisdiction, scheme, official source name/link, source date where stated and verified date. Unsupported requests return an “Insufficient evidence in current pilot records” state and display the coverage currently indexed. A conservative 0.48 score floor and a small explicit scope guard cover only tested unsupported categories; this cannot identify every possible out-of-scope query.
- HIGH RELEVANCE, PARTIAL EVIDENCE and INSUFFICIENT EVIDENCE refer to retrieved evidence only, not legal advice or current applicability.
- Newer records are not automatically called current. Supersession/revocation needs explicit source evidence and review.
- Relationships require exact source text and a page to be marked Verified.

## Evaluation and readiness

The hand-labeled 10-query pilot reports 10/10 expected-source top-1 and hit@3. A separate one-query-per-language smoke run reports 23/23 expected-source top-1 and hit@3, including 21/21 queries whose source language differed from the question language. These are small smoke tests, not representative national or language-quality estimates. The 23 queries are draft translations without independent native-speaker review. Recall@5, MRR, NDCG, statistical uncertainty, latency benchmark, and broad topic-wise performance are not measured.

See [evaluation/README.md](evaluation/README.md) for test queries, outputs and measured limits. [SUBMISSION_EVALUATION.md](SUBMISSION_EVALUATION.md) lists model calls and scope; [HACKATHON_CHECKLIST.md](HACKATHON_CHECKLIST.md) tracks submission readiness.

## Test status

The frontend production build and isolated API contract checks pass. The record audit checks all six seeded records and currently reports no missing required metadata. On the six-record corpus, the hand-labeled benchmark returns 10/10 expected-source top-1; six narrow unsupported-query cases are intercepted by deterministic scope rules. A separate smoke run gets 23/23 top-1 from one PM-KISAN query per language. These checks are small and curated; the negative cases do not measure general open-set rejection. The corpus is not nationwide.

## Roadmap

1. Import a verified source collection, index its Param 2 vectors, and benchmark retrieval quality.
2. Start with a small real set from eGazette/India Code and official State/UT department sources; record provenance, language, page count and text-extraction status.
3. Build a human-reviewed multilingual benchmark, including Roman-script/code-mixed questions where supported.
4. Add source-specific ingestion connectors and incremental update tracking.
5. Add reviewer authentication/roles, audit log and a verified relationship review workflow before production use.
6. Migrate storage/indexing for national scale; track availability gaps by jurisdiction and language.

## Data and library credits

- [eGazette of India](https://egazette.gov.in/) — Central and State Gazettes.
- [India Code](https://www.indiacode.nic.in/) — Central Acts and subordinate legislation.
- [Maharashtra Government GR portal](https://gr.maharashtra.gov.in/1145/Government-Resolutions/) — one official State source.
- [BharatGen Param 2 Embedding](https://bharatgen.com/models/text/param-2-embedding/) — multilingual model details.
- [PyMuPDF](https://pymupdf.readthedocs.io/) — text extraction from text-based PDFs.

Krushi Connect is a research prototype, not legal advice or a complete official national archive.
