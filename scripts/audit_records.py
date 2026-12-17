"""Audit the canonical source corpus and local SQLite records without printing secrets."""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backend.main import db
REQUIRED = ("title", "jurisdiction", "scheme_name", "source_name", "source_url", "verified_date", "applicable_conditions", "passages")
issues = []

for record in json.loads((ROOT / "data/seed_corpus.json").read_text()):
    missing = [key for key in REQUIRED if key not in record]
    if not record.get("source_url") or urlparse(record["source_url"]).scheme != "https":
        missing.append("official_https_source_url")
    j = record.get("jurisdiction") or {}
    if j.get("level") not in {"union", "state", "ut"} or (j.get("level") in {"state", "ut"} and not j.get("region_code")):
        missing.append("valid_jurisdiction")
    if record.get("verification_status") == "Verified" and not record.get("verified_date"):
        missing.append("verified_date_for_verified_record")
    for index, passage in enumerate(record.get("passages", [])):
        if not str(passage.get("passage_text", "")).strip():
            missing.append(f"passages[{index}].passage_text")
    if missing:
        issues.append({"source": "seed_corpus.json", "document_id": record.get("document_id", "unknown"), "missing_fields": sorted(set(missing))})

con = db()
rows = con.execute("select document_id,title,scheme_name,source_name,verified_date,source_url,jurisdiction_level,state_code,verification_status,applicable_conditions_json from documents order by document_id").fetchall()
for row in rows:
    missing = []
    for field in ("title", "scheme_name", "source_name", "verified_date", "jurisdiction_level"):
        if not row[field]:
            missing.append(field)
    if not row["source_url"] or urlparse(row["source_url"]).scheme != "https":
        missing.append("official_https_source_url")
    if row["jurisdiction_level"] in {"state", "ut"} and not row["state_code"]:
        missing.append("state_code")
    if row["verification_status"] == "Verified" and not row["verified_date"]:
        missing.append("verified_date_for_verified_record")
    try:
        conditions = json.loads(row["applicable_conditions_json"] or "[]")
        if not isinstance(conditions, list) or any(not str(x).strip() for x in conditions):
            missing.append("applicable_conditions")
    except (TypeError, json.JSONDecodeError):
        missing.append("applicable_conditions_json")
    if missing:
        issues.append({"source": "local_database", "document_id": row["document_id"], "title": row["title"], "missing_fields": sorted(set(missing))})
con.close()

print(f"AUDIT: {len(rows)} database records checked; {len(issues)} issues")
for issue in issues:
    print(f"{issue['source']} · {issue['document_id']} · missing/invalid: {', '.join(issue['missing_fields'])}")
if issues:
    raise SystemExit(1)
print("PASS: required evidence metadata and HTTPS source URLs are present.")
