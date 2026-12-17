# Krushi Connect — Short Product Evaluation

## Product and model use

Krushi Connect searches source passages from a small collection of official government records. It shows the cited passage, source URL, jurisdiction, and available dates; it does not generate answers.

BharatGen Param 2 Embedding is the only runtime AI model. The backend calls `POST /v1/embeddings` once for a query and once for each passage that needs indexing. Deterministic code combines cosine similarity with BM25-style keyword scores. There is no runtime LLM, second embedding model, neural reranker, AI OCR, or translation service.

## Results and limits

The current corpus contains 6 records and 28 passages: PM-KISAN portal text, PIB Hindi PM-KISAN text, PMFBY portal text, one Haryana PMFBY release, and RBI KCC directions in English and Hindi. One source is Haryana-only; the rest are Union / Central.

The 10 manually labeled positive queries produced 10/10 expected-source top-1 and 10/10 hit@3; 4/4 designated cross-language queries ranked their expected source first in a different language. Six listed unsupported-query examples returned insufficient evidence, but all six were intercepted by explicit deterministic scope rules. That result is a check of those rules, not general negative-retrieval accuracy.

A separate smoke run used one draft PM-KISAN query in each of 22 Scheduled languages plus English. It retrieved an expected source top-1 and in the top three in 23/23 cases; 21/21 cases with a different-language source ranked an expected source first. Draft translations have not received independent native-speaker review. This does not certify language quality or performance on other topics.

The corpus and query set are small and curated. There is no farmer user study, independent second annotator, BM25-only comparison, Recall@5, MRR, NDCG, or statistical uncertainty estimate. The 0.48 score floor is a retrieval cutoff, not calibrated confidence. The six guard cases do not measure whether unseen irrelevant queries are rejected.

## Checks

The production frontend build, Python syntax checks, strict evidence-record audit, and isolated API contract checks passed. The isolated QA fixture uses synthetic data and a temporary database; it is not part of the government corpus. The detailed query-level outputs and reproduction steps are in `evaluation/README.md`.

## Judge-facing assessment

- **Usefulness:** Relevant farmer need, with source-linked government text.
- **End-to-end:** Works when the API key is configured and the six-record seed corpus has been created. A clean checkout must run `scripts/seed_corpus.py`; it has no database by default.
- **Result quality:** Promising narrow retrieval evidence, not enough to claim broad multilingual accuracy.
- **Clarity:** Scope and limits are disclosed; a public GitHub link and team-submission details still need to be supplied through the official process.

Next priority: publish a clean public repository, test source retrieval with farmers, and expand the human-reviewed benchmark across schemes, jurisdictions, and languages.
