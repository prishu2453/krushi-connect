# Krushi Connect retrieval evaluation

Run date: 17 December 2026 (Asia/Kolkata)

## Scope and data

The seed corpus contains six official records and 28 passages: PM-KISAN portal text, a PIB Hindi PM-KISAN passage, PMFBY portal text, a Haryana PMFBY release, and English/Hindi RBI Kisan Credit Card directions. Five documents are Union / Central records; one is Haryana State guidance. The dataset is a small official-record search pilot, not an all-India collection.

## Hand-labeled positive retrieval checks

`benchmark_queries.json` contains 10 manually labeled questions. Each expected document was checked against the cited passage. With Param 2 query embeddings and the deterministic semantic + keyword ranker, the expected source ranked first in 10/10 and appeared in the top three in 10/10. Four designated cross-language cases ranked an expected source in a different language in 4/4 cases.

The 0.48 score floor is a retrieval cutoff, not a calibrated confidence. The sample is curated and small; it does not establish national coverage or broad accuracy. There is no independent second annotator, user study with farmers, BM25-only comparison, Recall@5, MRR, NDCG, statistical uncertainty estimate, or topic-wide language evaluation.

## Unsupported-query guard checks

`negative_queries.json` contains six examples for categories encoded in the deterministic scope rules: weather, current market prices, pesticide advice, a KCC credit-limit question absent from the passages, a PM-KISAN tractor-benefit question absent from the passages, and a Maharashtra crop-loan-waiver query outside this corpus. All six returned the insufficient-evidence response.

This is a **scope-guard smoke check**, not a 6/6 measurement of general negative retrieval accuracy: each query is intercepted by an explicit deterministic rule before vector ranking. It does not show that unseen wording or other out-of-scope topics will be rejected. The score floor and these rules cannot guarantee open-set detection across arbitrary queries.

## 23-language smoke check

`language_coverage_queries.json` tests one draft PM-KISAN annual-support query in each of the 22 Scheduled languages plus English against the English and Hindi PM-KISAN sources. The expected source ranked first and appeared in the top three for 23/23 queries. In 21 cases the top result language differed from the query language, and all 21 ranked an expected source first.

This is one topic and one source pair per language. Draft translations have not been independently reviewed by native speakers. It is evidence that the tested queries retrieved those passages, not a language certification or estimate of general cross-language accuracy. The interface translations are a separate feature and currently cover Marathi, Hindi, and English only.

## Reproduce from a clean checkout

Configure the team-issued Param 2 settings in the ignored `.env`, then start the API in one terminal:

```bash
source .venv/bin/activate
uvicorn backend.main:app --reload --port 8000
```

In another terminal:

```bash
source .venv/bin/activate
python3 scripts/seed_corpus.py
python3 scripts/audit_records.py
python3 qa/run_api_smoke.py
python3 evaluation/run_multilingual_benchmark.py
python3 evaluation/run_language_coverage.py
```

The two retrieval benchmarks each send one Param 2 query embedding call per query. Seeding calls Param 2 once for each passage that has no saved vector. The checked-in result files are dated run outputs and may change when the API, corpus, or query set changes.
