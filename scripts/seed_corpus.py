"""Import the checked six-record pilot and Param 2-index any missing passages."""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
SOURCES = json.loads((ROOT / "data/seed_corpus.json").read_text())


def request(path, method="GET", payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            return response.status, json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read().decode())


def metadata(record):
    return {key: record.get(key) for key in (
        "title", "scheme_name", "source_name", "jurisdiction", "source_url",
        "verified_date", "applicable_conditions", "publication_date",
        "verification_status", "document_status",
    )}


status, body = request("/api/status")
if status != 200 or not body.get("ready"):
    raise SystemExit(f"API is not ready: HTTP {status} {body}")
existing_status, existing_body = request("/api/documents")
if existing_status != 200:
    raise SystemExit(f"Could not list documents: HTTP {existing_status} {existing_body}")
existing = {row["document_id"] for row in existing_body.get("documents", [])}
if not body.get('param2_configured'):
    print('Param 2 is not configured; pilot records will be available in keyword-only mode.')

for record in SOURCES:
    ident = record["document_id"]
    if ident not in existing:
        code, result = request("/api/documents/import", "POST", record)
        if code != 200:
            raise SystemExit(f"Import failed for {ident}: HTTP {code} {result}")
        print(f"IMPORTED {ident}: {result.get('passages_created')} passages")
    else:
        path = "/api/documents/" + urllib.parse.quote(ident, safe="") + "/evidence-metadata"
        code, result = request(path, "PUT", metadata(record))
        if code != 200:
            raise SystemExit(f"Metadata migration failed for {ident}: HTTP {code} {result}")
        print(f"METADATA UPDATED {ident}")
    if body.get('param2_configured'):
        code, result = request(f"/api/embeddings/index/{urllib.parse.quote(ident, safe='')}", "POST", {})
        if code != 200:
            raise SystemExit(f"Indexing failed for {ident}: HTTP {code} {result}")
        print(f"INDEXED {ident}: {result.get('embedded_passages')} new passages at {result.get('dimensions')} dimensions")

code, result = request("/api/status")
print(f"CORPUS documents={result['documents']} passages={result['passages']} verified_relationships={result['relationships']}")
print(f"RECORD AUDIT {result['record_audit']['records_checked']} checked · {result['record_audit']['records_with_issues']} with missing metadata")
if result['record_audit']['records_with_issues']:
    raise SystemExit("Pilot record audit found missing required metadata; review /api/status and scripts/audit_records.py.")
