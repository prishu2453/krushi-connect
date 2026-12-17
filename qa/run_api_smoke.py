"""Isolated API contract checks with a temporary SQLite database; no production rows touched."""
import json, os, subprocess, sys, tempfile, time, urllib.request, urllib.error
from pathlib import Path
base=Path(__file__).resolve().parents[1]; tmp=Path(tempfile.mkdtemp(prefix='krushi-connect-qa-')); env=os.environ.copy(); env['GR_SUTRA_DB']=str(tmp/'qa.sqlite3'); env['PARAM2_API_KEY']=''
log=open(tmp/'server.log','w'); p=subprocess.Popen([sys.executable,'-m','uvicorn','backend.main:app','--host','127.0.0.1','--port','8011','--log-level','warning'],cwd=base,env=env,stdout=log,stderr=log); root='http://127.0.0.1:8011'
def req(path,method='GET',body=None):
    data=json.dumps(body,ensure_ascii=False).encode() if body is not None else None; headers={'Content-Type':'application/json'} if data is not None else {}; r=urllib.request.Request(root+path,data=data,headers=headers,method=method)
    try:
        with urllib.request.urlopen(r,timeout=30) as x:return x.status,json.loads(x.read().decode())
    except urllib.error.HTTPError as e:return e.code,json.loads(e.read().decode())
def check(name,ok): print(('PASS ' if ok else 'FAIL ')+name); return ok
fail=[]
def expect(name,ok):
    if not check(name,ok): fail.append(name)
try:
    for _ in range(80):
        try: code,st=req('/api/status'); break
        except Exception: time.sleep(.25)
    expect('API starts with empty isolated database',code==200 and st['documents']==0 and st['passages']==0)
    record={'document_id':'qa-one','gr_number':'QA-1','title':'Synthetic QA record','department':'Agriculture','scheme_name':'Synthetic fixture','source_name':'Synthetic QA issuer','jurisdiction':{'level':'state','region_code':'MH'},'source_url':'https://example.org/source','verified_date':'2026-12-17','applicable_conditions':[],'publication_date':None,'effective_date':None,'document_type':'Government Resolution','language':'English','original_pdf_url':'https://example.org/record.pdf','translation_url':None,'page_count':1,'data_source':'Synthetic fixture only','verification_status':'Verified','document_status':'Synthetic fixture for isolated API QA','passages':[{'page_number':1,'section':None,'passage_text':'A synthetic farmer support passage for API testing.','extraction_status':'text_extracted'}]}
    legacy={k:v for k,v in record.items() if k not in ('scheme_name','source_name','jurisdiction','verified_date','applicable_conditions','passages')}; legacy.update(jurisdiction_level='state',state_code='MH',pages=[{'page_number':1,'text':'legacy'}])
    c,_=req('/api/documents/import','POST',legacy);expect('Legacy or incomplete metadata schema rejected',c==422)
    c,body=req('/api/documents/import','POST',record);expect('Strict schema imports valid source metadata and passage',c==200 and body['passages_created']==1)
    c,_=req('/api/documents/import','POST',record);expect('Duplicate document ID rejected',c==409)
    bad={**record,'document_id':'qa-bad-date','verified_date':None,'verification_status':'Verified'};c,_=req('/api/documents/import','POST',bad);expect('Verified record cannot omit verified date',c==422)
    bad={**record,'document_id':'qa-bad-jurisdiction','jurisdiction':{'level':'union','region_code':'MH'}};c,_=req('/api/documents/import','POST',bad);expect('Union record cannot carry a state code',c==422)
    bad={**record,'document_id':'qa-bad-url','source_url':'http://example.org/source'};c,_=req('/api/documents/import','POST',bad);expect('Non-HTTPS official source URL rejected',c==422)
    c,listed=req('/api/documents'); item=listed['documents'][0];expect('Document listing exposes jurisdiction and conditions',c==200 and item['jurisdiction_label']=='Maharashtra State Only' and item['applicable_conditions']==[])
    c,st=req('/api/status');expect('Status exposes record audit and pilot scope',c==200 and st['record_audit']['records_checked']==1 and st['record_audit']['records_with_issues']==0 and st['pilot_coverage'])
    c,out=req('/api/search','POST',{'query':'weather in Pune tomorrow'});expect('Unsupported weather query returns insufficient evidence and coverage',c==200 and out['search_status']=='insufficient_evidence' and out['coverage'])
    c,out=req('/api/search','POST',{'query':'synthetic farmer support passage'});expect('Keyword retrieval returns a matching source passage',c==200 and bool(out['results']) and out['results'][0]['document_id']=='qa-one')
    c,_=req('/api/search','POST',{'query':'  '});expect('Blank query rejected',c==422)
    print('RESULT: isolated API schema, guard, coverage and keyword checks complete; only temporary synthetic fixture used.')
finally:
    p.terminate()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.kill()
    log.close()
if fail: raise SystemExit(f'{len(fail)} API smoke check(s) failed: '+', '.join(fail))
