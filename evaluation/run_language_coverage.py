"""Run one transparent smoke query per Param 2-listed language against PM-KISAN sources."""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = os.getenv("KRUSHI_CONNECT_API", "http://127.0.0.1:8000")
queries = json.loads((ROOT / "evaluation/language_coverage_queries.json").read_text())
expected = {"pmkisan-pib-hindi-2026-03", "pmkisan-portal-snapshot-2026-12-17"}
results = []
for item in queries:
    payload = json.dumps({"query": item["query"], "language": "Auto-detect", "limit": 10}, ensure_ascii=False).encode()
    request = urllib.request.Request(API + "/api/search", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            output = json.loads(response.read().decode())
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
        output = json.loads(error.read().decode())
    ranked = output.get("results", [])
    ids = [row["document_id"] for row in ranked]
    row = {
        **item,
        "http_status": status,
        "search_method": output.get("search_method"),
        "top1_document_id": ids[0] if ids else None,
        "top1_document_language": ranked[0].get("language") if ranked else None,
        "top3_document_ids": ids[:3],
        "top1_correct": bool(ids and ids[0] in expected),
        "hit_at_3": any(value in expected for value in ids[:3]),
        "cross_language_top1": bool(ranked and ranked[0].get("language") != item["language"]),
        "top1_score": ranked[0].get("score") if ranked else None,
    }
    results.append(row)
    print(f"{'PASS' if row['top1_correct'] else 'MISS'} {item['language']} ({item['script']}): {row['top1_document_id']}")
summary = {
    "query_count": len(results),
    "top1_correct": sum(row["top1_correct"] for row in results),
    "top1_accuracy": sum(row["top1_correct"] for row in results) / len(results) if results else None,
    "hit_at_3": sum(row["hit_at_3"] for row in results),
    "hit_at_3_rate": sum(row["hit_at_3"] for row in results) / len(results) if results else None,
    "cross_language_query_count": sum(row["cross_language_top1"] for row in results),
    "cross_language_top1_correct": sum(row["top1_correct"] and row["cross_language_top1"] for row in results),
    "scope": "One hand-drafted PM-KISAN annual-support query per Param 2-listed language, against a two-record English/Hindi source set. Draft translations are not independently native-speaker reviewed; this is a narrow retrieval smoke test, not a language quality certification.",
    "results": results,
}
path = ROOT / "evaluation/language_coverage_results.json"
path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
print(f"SUMMARY top1={summary['top1_correct']}/{len(results)} hit@3={summary['hit_at_3']}/{len(results)}")
print(f"WROTE {path}")
