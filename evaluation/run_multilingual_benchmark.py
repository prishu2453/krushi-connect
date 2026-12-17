"""Run labeled positive and negative retrieval checks against the local pilot API."""
import json, os, urllib.request, urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
API=os.getenv('KRUSHI_CONNECT_API','http://127.0.0.1:8000')
def search(query):
    payload=json.dumps({'query':query,'language':'Auto-detect','limit':10},ensure_ascii=False).encode()
    request=urllib.request.Request(API+'/api/search',data=payload,headers={'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(request,timeout=120) as response:return response.status,json.loads(response.read().decode())
    except urllib.error.HTTPError as error:return error.code,json.loads(error.read().decode())
positive=json.loads((ROOT/'evaluation/benchmark_queries.json').read_text()); negative=json.loads((ROOT/'evaluation/negative_queries.json').read_text())
results=[]
for item in positive:
    status,out=search(item['query']); ranked=out.get('results',[]); ids=[x['document_id'] for x in ranked]; expected=item['expected_any']
    row={**item,'http_status':status,'search_method':out.get('search_method'),'conclusion':out.get('conclusion'),'top1_document_id':ids[0] if ids else None,'top1_language':ranked[0].get('language') if ranked else None,'top3_document_ids':ids[:3],'top1_correct':bool(ids and ids[0] in expected),'hit_at_3':any(x in expected for x in ids[:3]),'cross_language_top1':bool(item.get('cross_language_query') and ranked and ranked[0].get('language')!=item['language']),'top3_scores':[x['score'] for x in ranked[:3]]}
    results.append(row); print(f"{'PASS' if row['top1_correct'] else 'MISS'} positive {item['id']}: {row['top1_document_id']}")
negative_results=[]
for item in negative:
    status,out=search(item['query']); ranked=out.get('results',[])
    row={**item,'http_status':status,'search_method':out.get('search_method'),'search_status':out.get('search_status'),'rejection_mechanism':out.get('search_method'),'insufficient_evidence':out.get('search_status')=='insufficient_evidence','top1_document_id':ranked[0]['document_id'] if ranked else None,'top1_score':ranked[0]['score'] if ranked else None,'pass':out.get('search_status')=='insufficient_evidence'}
    negative_results.append(row); print(f"{'PASS' if row['pass'] else 'FAIL'} negative {item['id']}: insufficient={row['insufficient_evidence']} score={row['top1_score']}")
summary={'query_count':len(results),'top1_correct':sum(x['top1_correct'] for x in results),'top1_accuracy':sum(x['top1_correct'] for x in results)/len(results) if results else None,'hit_at_3':sum(x['hit_at_3'] for x in results),'hit_at_3_rate':sum(x['hit_at_3'] for x in results)/len(results) if results else None,'cross_language_query_count':sum(bool(x.get('cross_language_query')) for x in results),'cross_language_top1_correct':sum(bool(x.get('cross_language_query')) and x['top1_correct'] and x['cross_language_top1'] for x in results),'cross_language_top1_accuracy':(sum(bool(x.get('cross_language_query')) and x['top1_correct'] and x['cross_language_top1'] for x in results)/sum(bool(x.get('cross_language_query')) for x in results)) if any(bool(x.get('cross_language_query')) for x in results) else None,'negative_query_count':len(negative_results),'negative_rejected':sum(x['pass'] for x in negative_results),'negative_rejection_rate':sum(x['pass'] for x in negative_results)/len(negative_results) if negative_results else None,'threshold_floor':0.48,'negative_test_type':'deterministic scope-guard smoke checks; each listed negative intentionally matches a hard-coded rule and does not measure general open-set rejection.','corpus_source':'data/seed_corpus.json','scope':'Small curated retrieval checks, not representative national coverage or calibrated confidence.','results':results,'negative_results':negative_results}
path=ROOT/'evaluation/results.json';path.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(f"SUMMARY positive top1={summary['top1_correct']}/{len(results)}; negatives rejected={summary['negative_rejected']}/{len(negative_results)}")
print(f'WROTE {path}')
if summary['top1_correct']!=len(results) or summary['negative_rejected']!=len(negative_results): raise SystemExit(1)
