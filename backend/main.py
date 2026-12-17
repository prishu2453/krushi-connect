"""GR SUTRA API. SUTRA AI uses Param 2 embeddings and deterministic retrieval."""
from __future__ import annotations
import json, math, os, re, sqlite3, time, urllib.request, urllib.error, difflib, ssl
from datetime import date
from pathlib import Path
from typing import Any, Literal
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, model_validator
from dotenv import load_dotenv

load_dotenv()

SUPPORTED_LANGUAGES={'Assamese','Bengali','Bodo','Dogri','Gujarati','Hindi','Kannada','Kashmiri','Konkani','Maithili','Malayalam','Manipuri','Marathi','Nepali','Odia','Punjabi','Sanskrit','Santali','Sindhi','Tamil','Telugu','Urdu','English'}
STATE_NAMES={'AN':'Andaman and Nicobar Islands','AP':'Andhra Pradesh','AR':'Arunachal Pradesh','AS':'Assam','BR':'Bihar','CH':'Chandigarh','CG':'Chhattisgarh','DN':'Dadra and Nagar Haveli and Daman and Diu','DL':'Delhi','GA':'Goa','GJ':'Gujarat','HR':'Haryana','HP':'Himachal Pradesh','JK':'Jammu and Kashmir','JH':'Jharkhand','KA':'Karnataka','KL':'Kerala','LA':'Ladakh','LD':'Lakshadweep','MP':'Madhya Pradesh','MH':'Maharashtra','MN':'Manipur','ML':'Meghalaya','MZ':'Mizoram','NL':'Nagaland','OD':'Odisha','PB':'Punjab','RJ':'Rajasthan','SK':'Sikkim','TN':'Tamil Nadu','TS':'Telangana','TR':'Tripura','UP':'Uttar Pradesh','UK':'Uttarakhand','WB':'West Bengal','PY':'Puducherry'}
DB_PATH = Path(os.getenv('GR_SUTRA_DB', 'data/gr_sutra.sqlite3'))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
app = FastAPI(title='Krushi Connect API', version='0.1.0', description='Official-record search pilot for agriculture support records.')
app.add_middleware(CORSMiddleware, allow_origins=['http://127.0.0.1:5173','http://localhost:5173'], allow_methods=['GET','POST','PUT'], allow_headers=['Content-Type'])

_search_times:list[float]=[]
@app.middleware('http')
async def public_demo_guard(request, call_next):
    if os.getenv('KRUSHI_READ_ONLY')=='1':
        if request.method in {'POST','PUT','PATCH','DELETE'} and request.url.path not in {'/api/search','/api/compare'}:
            return JSONResponse({'detail':'The public pilot is read-only.'},status_code=403)
        if request.method=='POST' and request.url.path=='/api/search':
            now=time.time()
            _search_times[:]=[stamp for stamp in _search_times if stamp>now-86400]
            limit=max(1,int(os.getenv('KRUSHI_SEARCH_LIMIT','100')))
            if len(_search_times)>=limit:
                return JSONResponse({'detail':'The public demo search limit has been reached. Please try again tomorrow.'},status_code=429)
            _search_times.append(now)
    return await call_next(request)

def db():
    con=sqlite3.connect(DB_PATH); con.row_factory=sqlite3.Row
    con.execute('''CREATE TABLE IF NOT EXISTS documents(document_id TEXT PRIMARY KEY, gr_number TEXT NOT NULL, title TEXT NOT NULL, department TEXT NOT NULL, publication_date TEXT, effective_date TEXT, document_type TEXT NOT NULL, language TEXT NOT NULL, original_pdf_url TEXT NOT NULL, translation_url TEXT, source_url TEXT NOT NULL, page_count INTEGER, document_status TEXT NOT NULL, data_source TEXT NOT NULL, verification_status TEXT NOT NULL, full_text TEXT NOT NULL DEFAULT '', jurisdiction_level TEXT NOT NULL DEFAULT 'state', state_code TEXT, scheme_name TEXT, source_name TEXT, verified_date TEXT, applicable_conditions_json TEXT NOT NULL DEFAULT '[]')''')
    con.execute('''CREATE TABLE IF NOT EXISTS passages(passage_id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL, page_number INTEGER NOT NULL, section TEXT, paragraph_text TEXT NOT NULL, language TEXT NOT NULL, chunk_index INTEGER NOT NULL, embedding TEXT, extraction_status TEXT NOT NULL, FOREIGN KEY(document_id) REFERENCES documents(document_id))''')
    con.execute('''CREATE TABLE IF NOT EXISTS relationships(id INTEGER PRIMARY KEY AUTOINCREMENT, source_document_id TEXT NOT NULL, target_document_id TEXT NOT NULL, relationship_type TEXT NOT NULL, evidence_text TEXT NOT NULL, source_page INTEGER, verification_status TEXT NOT NULL, verification_method TEXT NOT NULL)''')
    existing={row[1] for row in con.execute('PRAGMA table_info(documents)')}
    if 'jurisdiction_level' not in existing: con.execute("ALTER TABLE documents ADD COLUMN jurisdiction_level TEXT NOT NULL DEFAULT 'state'")
    if 'state_code' not in existing: con.execute('ALTER TABLE documents ADD COLUMN state_code TEXT')
    for name,definition in [('scheme_name','TEXT'),('source_name','TEXT'),('verified_date','TEXT'),('applicable_conditions_json',"TEXT NOT NULL DEFAULT '[]'")]:
        if name not in existing: con.execute(f'ALTER TABLE documents ADD COLUMN {name} {definition}')
    con.commit(); return con

def configured(): return bool(os.getenv('PARAM2_BASE_URL') and os.getenv('PARAM2_ENDPOINT') and os.getenv('PARAM2_API_KEY'))

class SearchRequest(BaseModel):
    query:str=Field(min_length=1,max_length=5000); language:str='Auto-detect'; department:str|None=None; date_from:str|None=None; date_to:str|None=None; jurisdiction_level:str|None=None; state_code:str|None=None; limit:int=10

class JurisdictionInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    level:Literal['union','state','ut']
    region_code:str|None

class PassageInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    page_number:int=Field(ge=1)
    section:str|None=None
    passage_text:str=Field(min_length=1)
    extraction_status:Literal['text_extracted','unavailable']='text_extracted'

class EvidenceMetadata(BaseModel):
    model_config=ConfigDict(extra='forbid')
    title:str=Field(min_length=1)
    scheme_name:str=Field(min_length=1)
    source_name:str=Field(min_length=1)
    jurisdiction:JurisdictionInput
    source_url:str=Field(min_length=8)
    verified_date:date|None
    applicable_conditions:list[str]
    publication_date:date|None=None
    verification_status:Literal['Verified','Unverified']='Unverified'
    document_status:str='Source metadata requires review'

    @model_validator(mode='after')
    def verified_date_required_for_verified_record(self):
        if self.verification_status=='Verified' and self.verified_date is None:
            raise ValueError('verified_date is required when verification_status is Verified.')
        return self

class DocumentImport(EvidenceMetadata):
    document_id:str=Field(min_length=1)
    gr_number:str=''
    department:str=Field(min_length=1)
    effective_date:date|None=None
    document_type:str='Government record'
    language:str
    original_pdf_url:str|None=None
    translation_url:str|None=None
    page_count:int|None=None
    data_source:str=Field(min_length=1)
    passages:list[PassageInput]=Field(min_length=1)

    @model_validator(mode='after')
    def check_language(self):
        if self.language not in SUPPORTED_LANGUAGES: raise ValueError('language must be one of the 22 Scheduled languages or English.')
        return self

class MetadataUpdate(EvidenceMetadata):
    pass
class CompareRequest(BaseModel):
    document_a:str; document_b:str

class RelationshipInput(BaseModel):
    source_document_id:str; target_document_id:str; relationship_type:str; evidence_text:str; source_page:int|None=None; verification_status:str='Unverified'; verification_method:str='Manual review required'

def jurisdiction_values(jurisdiction:JurisdictionInput):
    code=jurisdiction.region_code.upper() if jurisdiction.region_code else None
    if jurisdiction.level=='union' and code: raise HTTPException(422,'Union / Central records must have jurisdiction.region_code set to null.')
    if jurisdiction.level in {'state','ut'} and code not in STATE_NAMES: raise HTTPException(422,'State / UT records require a valid jurisdiction.region_code.')
    if jurisdiction.level=='union': label='Union / Central'
    elif code=='HR': label='Haryana State Only'
    else: label=f"{STATE_NAMES.get(code,'Unknown region')} {'Union Territory' if jurisdiction.level=='ut' else 'State Only'}"
    return jurisdiction.level,code,label

def record_audit(con):
    rows=con.execute('select document_id,title,scheme_name,source_name,verified_date,source_url,jurisdiction_level,state_code from documents order by document_id').fetchall()
    issues=[]
    for row in rows:
        missing=[]
        if not row['title']: missing.append('title')
        if not row['scheme_name']: missing.append('scheme_name')
        if not row['source_name']: missing.append('source_name')
        if not row['verified_date']: missing.append('verified_date')
        if not row['source_url'] or not row['source_url'].lower().startswith('https://'): missing.append('official_https_source_url')
        if not row['jurisdiction_level'] or (row['jurisdiction_level'] in {'state','ut'} and not row['state_code']): missing.append('jurisdiction')
        if missing: issues.append({'document_id':row['document_id'],'title':row['title'],'missing_fields':missing})
    return {'records_checked':len(rows),'records_with_issues':len(issues),'issues':issues}

def pilot_coverage(con=None):
    own=con is None
    con=con or db()
    rows=con.execute('''select scheme_name,jurisdiction_level,state_code,count(*) record_count from documents group by scheme_name,jurisdiction_level,state_code order by scheme_name''').fetchall()
    if own: con.close()
    coverage=[]
    for row in rows:
        code=row['state_code']; level=row['jurisdiction_level']
        if level=='union': label='Union / Central'
        elif code=='HR': label='Haryana State Only'
        else: label=f"{STATE_NAMES.get(code,'Unknown region')} {'Union Territory' if level=='ut' else 'State Only'}"
        coverage.append({'scheme_name':row['scheme_name'] or 'Unclassified legacy record','jurisdiction':label,'record_count':row['record_count']})
    return coverage

OUT_OF_SCOPE_RULES=[
    ('Live weather information',r'\b(weather|forecast|rain tomorrow|temperature tomorrow)\b|मौसम|हवामान|पाऊस|बारिश'),
    ('Live market prices',r'\b(latest|today.?s?|current)\b.{0,35}\b(price|rate|market price|mandi)\b|\b(onion price|market rate)\b|आज.{0,25}(भाव|किंमत|दाम)|बाजारभाव|मंडी भाव'),
    ('Crop-treatment advice',r'\b(pesticide|spray|dosage|dose to spray|treat tomato|crop disease treatment)\b|फवारणी.{0,20}(मात्रा|औषध)|कीटकनाशक|कीटनाशक|दवा छिड़क'),
    ('KCC credit limit is not in the indexed passages',r'\b(kcc|kisan credit card)\b.{0,45}\b(credit limit|loan limit|maximum limit|maximum amount)\b'),
    ('PM-KISAN tractor benefit is not in the indexed passages',r'\b(pm.?kisan|pm.?kisan samman)\b.{0,45}\b(free tractor|tractor subsidy|tractor benefit)\b|पीएम.?किसान.{0,35}ट्र.?क्टर'),
    ('Maharashtra crop-loan-waiver GR is absent from the pilot',r'\b(maharashtra|maharashtra state)\b.{0,50}\b(crop loan waiver|loan waiver|karj mafi)\b'),
]

def out_of_scope_reason(query:str):
    normalized=query.casefold()
    for reason,pattern in OUT_OF_SCOPE_RULES:
        if re.search(pattern,normalized,re.IGNORECASE): return reason
    return None

def validate_evidence_metadata(record:EvidenceMetadata):
    if not record.source_url.lower().startswith('https://'):
        raise HTTPException(422,'source_url must be an HTTPS official source URL.')
    jurisdiction_values(record.jurisdiction)
    if any(not condition.strip() for condition in record.applicable_conditions):
        raise HTTPException(422,'applicable_conditions must contain only non-empty source-backed statements; use an empty list when none are stated.')

@app.get('/api/status')
def status():
    con=db(); docs=con.execute('select count(*) from documents').fetchone()[0]; passages=con.execute('select count(*) from passages').fetchone()[0]; rels=con.execute("select count(*) from relationships where verification_status='Verified'").fetchone()[0]
    jurisdictions=[dict(r) for r in con.execute('select jurisdiction_level,state_code,count(*) document_count from documents group by jurisdiction_level,state_code').fetchall()]; con.close()
    con=db(); audit=record_audit(con); coverage=pilot_coverage(con); con.close()
    return {'ready':True,'documents':docs,'passages':passages,'relationships':rels,'jurisdictions':jurisdictions,'pilot_coverage':coverage,'record_audit':audit,'insufficient_evidence_threshold':max(0.48,float(os.getenv('GR_SUTRA_MIN_SCORE','0.48'))),'param2_configured':configured(),'write_enabled':os.getenv('KRUSHI_READ_ONLY')!='1','dimensions':os.getenv('PARAM2_DIMENSIONS','2048'),'runtime_models':['BharatGen Param 2 Embedding'] if configured() else [],'search_modes':['keyword']+(['Param 2 semantic + keyword'] if configured() else [])}

def tokens(s:str): return re.findall(r'[\w\u0900-\u097f]+',s.casefold(),re.UNICODE)
def cosine(a:list[float],b:list[float])->float:
    if len(a)!=len(b) or not a:return 0.0
    dot=sum(x*y for x,y in zip(a,b)); na=math.sqrt(sum(x*x for x in a)); nb=math.sqrt(sum(y*y for y in b))
    return dot/(na*nb) if na and nb else 0.0

def extract_path(obj:Any,path:str):
    cur=obj
    for key in path.split('.'):
        cur=cur[int(key)] if key.isdigit() and isinstance(cur,list) else cur[key]
    return cur

def param2_embed(text:str, kind:str='query')->tuple[list[float],float]:
    """Call the documented BharatGen Param 2 embeddings REST API."""
    if not configured(): raise RuntimeError('Param 2 API is not configured. Supply the official API specification and environment settings.')
    template=json.loads(os.getenv('PARAM2_REQUEST_TEMPLATE','{"model":"param2-embedding","input":"{{text}}"}'))
    def fill(v):
        if isinstance(v,str): return v.replace('{{text}}',text).replace('{{kind}}',kind).replace('{{dimensions}}',os.getenv('PARAM2_DIMENSIONS','2048'))
        if isinstance(v,list):return [fill(x) for x in v]
        if isinstance(v,dict):return {k:fill(x) for k,x in v.items()}
        return v
    body=json.dumps(fill(template)).encode(); headers={'Content-Type':'application/json','Accept':'application/json'}
    key=os.environ['PARAM2_API_KEY']; auth_name=os.getenv('PARAM2_AUTH_HEADER_NAME','Authorization'); scheme=os.getenv('PARAM2_AUTH_SCHEME','Bearer')
    headers[auth_name]=(scheme+' ' if scheme else '')+key
    headers['User-Agent']=os.getenv('PARAM2_USER_AGENT','curl/8.7.1')
    base=os.getenv('PARAM2_BASE_URL','https://api-3cf4b59f.bharatgen.com').rstrip('/'); endpoint=os.getenv('PARAM2_ENDPOINT','/v1/embeddings').lstrip('/'); req=urllib.request.Request(base+'/'+endpoint,data=body,headers=headers,method=os.getenv('PARAM2_METHOD','POST'))
    timeout=float(os.getenv('PARAM2_TIMEOUT_SECONDS','30')); retries=int(os.getenv('PARAM2_RETRIES','2')); start=time.perf_counter(); last=None
    try:
        import certifi
        tls_context=ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        tls_context=ssl.create_default_context()
    for attempt in range(retries+1):
        try:
            with urllib.request.urlopen(req,timeout=timeout,context=tls_context) as res: data=json.loads(res.read().decode())
            vec=extract_path(data,os.getenv('PARAM2_VECTOR_PATH','data.0.embedding')); vec=[float(v) for v in vec]
            expected=int(os.getenv('PARAM2_DIMENSIONS','2048'))
            if len(vec)!=expected: raise RuntimeError(f'Param 2 vector dimension mismatch: expected {expected}, received {len(vec)}')
            return vec,(time.perf_counter()-start)*1000
        except urllib.error.HTTPError as e:
            last=f'HTTP {e.code}: {e.read().decode(errors="replace")[:400]}'
            if e.code not in (429,500,502,503,504) or attempt==retries: break
            time.sleep(min(2**attempt,5))
        except Exception as e:
            last=str(e)
            if attempt==retries: break
            time.sleep(min(2**attempt,5))
    raise RuntimeError(f'Param 2 request failed: {last}')

def bm25(query:str, docs:list[sqlite3.Row]):
    q=tokens(query); corpus=[tokens(d['paragraph_text']) for d in docs]; N=max(1,len(corpus)); avg=sum(map(len,corpus))/N or 1; scores=[]
    dfs={w:sum(1 for text in corpus if w in set(text)) for w in set(q)}
    for d,words in zip(docs,corpus):
        freq={w:words.count(w) for w in set(q)}; score=0.0
        for w in q:
            f=freq.get(w,0)
            if f: score+=math.log(1+(N-dfs[w]+.5)/(dfs[w]+.5))*(f*2.2)/(f+1.2*(.25+.75*len(words)/avg))
        scores.append((score,d))
    maxscore=max([x for x,_ in scores] or [0]) or 1
    return [(s/maxscore,d) for s,d in scores]

@app.post('/api/search')
def search(req:SearchRequest):
    query=req.query.strip()
    if not query: raise HTTPException(422,'Enter a search query.')
    if req.limit<1 or req.limit>50: raise HTTPException(422,'limit must be between 1 and 50.')
    coverage=pilot_coverage()
    scope_reason=out_of_scope_reason(query)
    if scope_reason:
        return {'query':query,'language':req.language,'search_method':'deterministic scope guard','search_status':'insufficient_evidence','document_count':0,'results':[],'conclusion':'INSUFFICIENT EVIDENCE','message':f'Insufficient evidence in current pilot records. This query is outside the indexed evidence scope ({scope_reason}).','coverage':coverage,'embedding_latency_ms':None}
    con=db(); where=[]; args=[]
    if req.language.casefold() not in {'auto-detect','any language'}:
        if req.language not in SUPPORTED_LANGUAGES: con.close(); raise HTTPException(422,'Choose a supported language.')
        where.append('d.language = ?'); args.append(req.language)
    if req.department: where.append('d.department = ?'); args.append(req.department)
    if req.jurisdiction_level: where.append('d.jurisdiction_level = ?'); args.append(req.jurisdiction_level)
    if req.state_code: where.append('d.state_code = ?'); args.append(req.state_code)
    if req.date_from: where.append('d.publication_date >= ?'); args.append(req.date_from)
    if req.date_to: where.append('d.publication_date <= ?'); args.append(req.date_to)
    sql='SELECT p.*,d.title,d.gr_number,d.department,d.publication_date,d.language,d.original_pdf_url,d.document_status,d.verification_status,d.source_url,d.jurisdiction_level,d.state_code,d.scheme_name,d.source_name,d.verified_date,d.applicable_conditions_json FROM passages p JOIN documents d ON d.document_id=p.document_id'
    if where:sql+=' WHERE '+' AND '.join(where)
    rows=con.execute(sql,args).fetchall(); con.close()
    mode='keyword'; qvec=None; latency=None
    if configured():
        try:qvec,latency=param2_embed(query,'query'); mode='Param 2 semantic + keyword'
        except Exception as exc: raise HTTPException(502,'Param 2 request failed. Check server configuration and try again.')
    scored=bm25(query,rows); output=[]
    for kw,r in scored:
        semantic=0.0
        if qvec and r['embedding']:
            try: semantic=max(0.0,cosine(qvec,json.loads(r['embedding'])))
            except Exception: semantic=0.0
        score=(.75*semantic+.25*kw) if qvec else kw
        if score<=0:continue
        source_date=r['publication_date'] or None
        output.append({'document_id':r['document_id'],'title':r['title'],'gr_number':r['gr_number'],'department':r['department'],'scheme_name':r['scheme_name'],'source_name':r['source_name'],'publication_date':source_date,'verified_date':r['verified_date'],'language':r['language'],'jurisdiction_level':r['jurisdiction_level'],'state_code':r['state_code'],'jurisdiction_label':('Union / Central' if r['jurisdiction_level']=='union' else ('Haryana State Only' if r['state_code']=='HR' else f"{STATE_NAMES.get(r['state_code'],'Unknown region')} {'Union Territory' if r['jurisdiction_level']=='ut' else 'State Only'}")),'applicable_conditions':json.loads(r['applicable_conditions_json'] or '[]'),'score':round(score,4),'passage':r['paragraph_text'],'page_number':r['page_number'],'section':r['section'],'source_url':r['source_url'],'pdf_url':r['original_pdf_url'],'status':r['document_status'] or 'Unverified'})
    output.sort(key=lambda x:x['score'],reverse=True); output=output[:req.limit]
    threshold=max(0.48,float(os.getenv('GR_SUTRA_MIN_SCORE','0.48'))); output=[x for x in output if x['score']>=threshold]
    conclusion='HIGH RELEVANCE' if output and output[0]['score']>=.55 else ('PARTIAL EVIDENCE' if output else 'INSUFFICIENT EVIDENCE')
    message=f'{conclusion} · {mode} · Similarity is a retrieval signal, not a confidence or legal-correctness score.' if output else 'Insufficient evidence in current pilot records. No passage met the pilot retrieval floor; this does not establish that no such government record exists.'
    return {'query':query,'language':req.language,'search_method':mode,'search_status':'complete' if output else 'insufficient_evidence','document_count':len({x['document_id'] for x in output}),'results':output,'conclusion':conclusion,'message':message,'coverage':coverage if not output else None,'embedding_latency_ms':round(latency,2) if latency is not None else None}

@app.post('/api/documents/import')
def import_document(doc:DocumentImport):
    validate_evidence_metadata(doc)
    jurisdiction_level,state_code,_=jurisdiction_values(doc.jurisdiction)
    original_pdf_url=doc.original_pdf_url or doc.source_url
    for label,url in [('original_pdf_url',original_pdf_url),('translation_url',doc.translation_url)]:
        if url and not url.lower().startswith('https://'): raise HTTPException(422,f'{label} must use HTTPS.')
    if not doc.passages: raise HTTPException(422,'Provide at least one page-numbered passage_text; scanned pages must be marked unavailable.')
    if doc.language not in SUPPORTED_LANGUAGES: raise HTTPException(422,'Choose one of the 22 Scheduled languages or English.')
    if doc.verification_status=='Verified' and doc.verified_date is None: raise HTTPException(422,'verified_date is required for a Verified record.')
    con=db()
    try:
        if con.execute('select 1 from documents where document_id=?',(doc.document_id,)).fetchone(): raise HTTPException(409,'A document with this ID already exists.')
        con.execute('''INSERT INTO documents(document_id,gr_number,title,department,publication_date,effective_date,document_type,language,original_pdf_url,translation_url,source_url,page_count,document_status,data_source,verification_status,full_text,jurisdiction_level,state_code,scheme_name,source_name,verified_date,applicable_conditions_json) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',(doc.document_id,doc.gr_number,doc.title,doc.department,doc.publication_date.isoformat() if doc.publication_date else None,doc.effective_date.isoformat() if doc.effective_date else None,doc.document_type,doc.language,original_pdf_url,doc.translation_url,doc.source_url,doc.page_count,doc.document_status,doc.data_source,doc.verification_status,'\n'.join(p.passage_text for p in doc.passages),jurisdiction_level,state_code,doc.scheme_name,doc.source_name,doc.verified_date.isoformat() if doc.verified_date else None,json.dumps(doc.applicable_conditions,ensure_ascii=False)))
        con.execute('delete from passages where document_id=?',(doc.document_id,))
        for page in doc.passages:
            pn=page.page_number; text=page.passage_text; extraction=page.extraction_status
            # Paragraph-level chunks preserve the page and source passage boundaries.
            chunks=[x.strip() for x in re.split(r'\n\s*\n|(?<=[.!?।])\s+',text) if x.strip()]
            for i,chunk in enumerate(chunks): con.execute('INSERT INTO passages(document_id,page_number,section,paragraph_text,language,chunk_index,embedding,extraction_status) VALUES(?,?,?,?,?,?,?,?)',(doc.document_id,pn,page.section,chunk,doc.language,i,None,extraction))
        con.commit()
    finally:con.close()
    return {'ok':True,'document_id':doc.document_id,'passages_created':sum(max(1,len(re.split(r'\n\s*\n|(?<=[.!?।])\s+',p.passage_text.strip()))) for p in doc.passages if p.passage_text.strip()),'message':'Imported the strict evidence record. A record remains unverified unless a person has checked its official source and entered verified_date.'}

@app.put('/api/documents/{document_id}/evidence-metadata')
def update_evidence_metadata(document_id:str,record:MetadataUpdate):
    validate_evidence_metadata(record)
    jurisdiction_level,state_code,_=jurisdiction_values(record.jurisdiction)
    con=db()
    if not con.execute('select 1 from documents where document_id=?',(document_id,)).fetchone():
        con.close(); raise HTTPException(404,'Document not found.')
    con.execute('''update documents set title=?,scheme_name=?,source_name=?,jurisdiction_level=?,state_code=?,source_url=?,publication_date=?,verified_date=?,applicable_conditions_json=?,verification_status=?,document_status=? where document_id=?''',(record.title,record.scheme_name,record.source_name,jurisdiction_level,state_code,record.source_url,record.publication_date.isoformat() if record.publication_date else None,record.verified_date.isoformat() if record.verified_date else None,json.dumps(record.applicable_conditions,ensure_ascii=False),record.verification_status,record.document_status,document_id))
    con.commit();con.close();return {'ok':True,'document_id':document_id}

@app.post('/api/relationships')
def add_relationship(rel:RelationshipInput):
    if rel.relationship_type not in {'AMENDS','PARTIALLY_AMENDS','SUPERSEDES','REVOKES','REPLACES','CLARIFIES','REFERENCES','EXTENDS'}:raise HTTPException(400,'Unsupported relationship type.')
    if rel.verification_status not in {'Verified','Unverified'}: raise HTTPException(400,'verification_status must be Verified or Unverified.')
    if rel.source_document_id==rel.target_document_id: raise HTTPException(400,'A document cannot relate to itself.')
    if rel.verification_status=='Verified' and (not rel.source_page or not rel.evidence_text.strip()):raise HTTPException(400,'Verified relationships require exact evidence text and source page.')
    con=db(); exists=con.execute('select count(*) from documents where document_id in (?,?)',(rel.source_document_id,rel.target_document_id)).fetchone()[0]
    if exists!=2:con.close(); raise HTTPException(404,'Both referenced documents must be indexed.')
    if rel.verification_status=='Verified':
        evidence=con.execute('select 1 from passages where document_id=? and page_number=? and instr(paragraph_text,?)>0',(rel.source_document_id,rel.source_page,rel.evidence_text.strip())).fetchone()
        if not evidence: con.close(); raise HTTPException(400,'Verified evidence must match extracted text on the cited source page.')
    con.execute('insert into relationships(source_document_id,target_document_id,relationship_type,evidence_text,source_page,verification_status,verification_method) values(?,?,?,?,?,?,?)',(rel.source_document_id,rel.target_document_id,rel.relationship_type,rel.evidence_text,rel.source_page,rel.verification_status,rel.verification_method));con.commit();con.close();return {'ok':True}


@app.post('/api/compare')
def compare_documents(req:CompareRequest):
    if req.document_a==req.document_b: raise HTTPException(400,'Choose two different documents to compare.')
    con=db(); docs=[]
    for ident in (req.document_a,req.document_b):
        d=con.execute('select document_id,title,gr_number from documents where document_id=?',(ident,)).fetchone()
        if not d:con.close();raise HTTPException(404,f'Document not found: {ident}')
        rows=con.execute('select page_number,paragraph_text from passages where document_id=? order by page_number,chunk_index',(ident,)).fetchall()
        docs.append((dict(d),[dict(x) for x in rows]))
    con.close()
    a,b=docs; sm=difflib.SequenceMatcher(a=[x['paragraph_text'] for x in a[1]],b=[x['paragraph_text'] for x in b[1]],autojunk=False); changes=[]
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag=='equal':
            for x,y in zip(a[1][i1:i2],b[1][j1:j2]):changes.append({'change':'unchanged','text_a':x['paragraph_text'],'text_b':y['paragraph_text'],'page_a':x['page_number'],'page_b':y['page_number']})
        elif tag=='replace':
            n=max(i2-i1,j2-j1)
            for k in range(n):
                x=a[1][i1+k] if i1+k<i2 else None; y=b[1][j1+k] if j1+k<j2 else None
                changes.append({'change':'modified','text_a':x['paragraph_text'] if x else None,'text_b':y['paragraph_text'] if y else None,'page_a':x['page_number'] if x else None,'page_b':y['page_number'] if y else None})
        elif tag=='delete':
            for x in a[1][i1:i2]:changes.append({'change':'removed','text_a':x['paragraph_text'],'text_b':None,'page_a':x['page_number'],'page_b':None})
        elif tag=='insert':
            for y in b[1][j1:j2]:changes.append({'change':'added','text_a':None,'text_b':y['paragraph_text'],'page_a':None,'page_b':y['page_number']})
    return {'document_a':a[0],'document_b':b[0],'changes':changes,'note':'Textual differences do not establish legal effect.'}

@app.get('/api/documents')
def documents():
    con=db(); rows=con.execute('select d.*,count(p.passage_id) passage_count from documents d left join passages p using(document_id) group by d.document_id order by publication_date desc').fetchall();con.close()
    items=[]
    for row in rows:
        item=dict(row); item['applicable_conditions']=json.loads(item.pop('applicable_conditions_json') or '[]')
        level=item.get('jurisdiction_level'); code=item.get('state_code')
        item['jurisdiction_label']='Union / Central' if level=='union' else ('Haryana State Only' if code=='HR' else f"{STATE_NAMES.get(code,'Unknown region')} {'Union Territory' if level=='ut' else 'State Only'}")
        items.append(item)
    return {'documents':items}

@app.get('/api/relationships')
def relationships():
    con=db(); rows=con.execute('''select r.*,s.title source_title,s.gr_number source_gr,s.publication_date source_date,t.title target_title,t.gr_number target_gr,t.publication_date target_date from relationships r join documents s on s.document_id=r.source_document_id join documents t on t.document_id=r.target_document_id''').fetchall();con.close();return {'relationships':[dict(r) for r in rows]}

@app.post('/api/embeddings/index/{document_id}')
def index_embeddings(document_id:str):
    if not configured():raise HTTPException(503,'Param 2 API is not configured. The official API specification and credentials are required before embedding calls.')
    con=db(); rows=con.execute('select passage_id,paragraph_text from passages where document_id=? and embedding is null',(document_id,)).fetchall();done=0;lat=[]
    try:
        for r in rows:
            vec,ms=param2_embed(r['paragraph_text'],'document');con.execute('update passages set embedding=? where passage_id=?',(json.dumps(vec),r['passage_id']));done+=1;lat.append(ms)
        con.commit()
    except Exception as exc:con.rollback();raise HTTPException(502,'Param 2 request failed. Check server configuration and try again.')
    finally:con.close()
    return {'ok':True,'embedded_passages':done,'dimensions':int(os.getenv('PARAM2_DIMENSIONS','2048')),'mean_api_latency_ms':round(sum(lat)/len(lat),2) if lat else None}

@app.post('/api/documents/import-pdf')
async def import_pdf(file:UploadFile=File(...)):
    if not file.filename or not file.filename.lower().endswith('.pdf'):raise HTTPException(400,'Upload a PDF file.')
    data=await file.read(25*1024*1024+1)
    if len(data)>25*1024*1024:raise HTTPException(413,'PDF exceeds the 25 MB upload limit.')
    if not data.startswith(b'%PDF-'):raise HTTPException(400,'The uploaded file does not have a valid PDF header.')
    try:
        import fitz
        pdf=fitz.open(stream=data,filetype='pdf'); pages=[]
        for i,p in enumerate(pdf):
            text=p.get_text('text').strip();pages.append({'page_number':i+1,'text':text,'extraction_status':'text_extracted' if text else 'unavailable'})
    except ImportError:raise HTTPException(503,'Install PyMuPDF to extract PDF text: pip install pymupdf')
    except Exception as exc:raise HTTPException(400,'Could not read this PDF. Check that the file is valid and not password protected.') from exc
    return {'filename':file.filename,'page_count':len(pages),'pages':pages,'note':'PDF metadata has not been verified or imported. Scanned or empty pages are marked unavailable; no OCR was run.'}


DIST_DIR=Path(__file__).resolve().parents[1]/'dist'
if DIST_DIR.is_dir():
    app.mount('/',StaticFiles(directory=str(DIST_DIR),html=True),name='frontend')
