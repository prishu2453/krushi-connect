import React, {useState} from 'react';
import Upload from 'lucide-react/icons/upload';
import FileText from 'lucide-react/icons/file-text';
import LoaderCircle from 'lucide-react/icons/loader-circle';
import ArrowRight from 'lucide-react/icons/arrow-right';

type Props={onImported:()=>void};
const languages=['Assamese','Bengali','Bodo','Dogri','Gujarati','Hindi','Kannada','Kashmiri','Konkani','Maithili','Malayalam','Manipuri','Marathi','Nepali','Odia','Punjabi','Sanskrit','Santali','Sindhi','Tamil','Telugu','Urdu','English'];
const states=[['AP','Andhra Pradesh'],['AR','Arunachal Pradesh'],['AS','Assam'],['BR','Bihar'],['CG','Chhattisgarh'],['GA','Goa'],['GJ','Gujarat'],['HR','Haryana'],['HP','Himachal Pradesh'],['JH','Jharkhand'],['KA','Karnataka'],['KL','Kerala'],['MP','Madhya Pradesh'],['MH','Maharashtra'],['MN','Manipur'],['ML','Meghalaya'],['MZ','Mizoram'],['NL','Nagaland'],['OD','Odisha'],['PB','Punjab'],['RJ','Rajasthan'],['SK','Sikkim'],['TN','Tamil Nadu'],['TS','Telangana'],['TR','Tripura'],['UP','Uttar Pradesh'],['UK','Uttarakhand'],['WB','West Bengal']];
const uts=[['AN','Andaman and Nicobar Islands'],['CH','Chandigarh'],['DN','Dadra and Nagar Haveli and Daman and Diu'],['DL','Delhi'],['JK','Jammu and Kashmir'],['LA','Ladakh'],['LD','Lakshadweep'],['PY','Puducherry']];

export default function DocumentIntake({onImported}:Props){
 const [file,setFile]=useState<File|null>(null);
 const [pages,setPages]=useState<any[]|null>(null);
 const [busy,setBusy]=useState(false);
 const [message,setMessage]=useState('');
 const [error,setError]=useState(false);
 const [open,setOpen]=useState(false);
 const [level,setLevel]=useState('state');
 const [stateCode,setStateCode]=useState('MH');

 async function extract(e:React.FormEvent<HTMLFormElement>){
  e.preventDefault();if(!file)return;
  setBusy(true);setMessage('');setError(false);
  try{
   const body=new FormData();body.append('file',file);
   const response=await fetch('/api/documents/import-pdf',{method:'POST',body});
   const data=await response.json();if(!response.ok)throw new Error(data.detail||'PDF extraction failed.');
   setPages(data.pages||[]);
   const readable=(data.pages||[]).filter((p:any)=>p.text?.trim()).length;
   setMessage(`${data.page_count} pages checked · ${readable} pages contain extractable text. Review the source metadata before saving.`);
  }catch(err:any){setError(true);setMessage(err.message||'Could not read the PDF.');}
  finally{setBusy(false);}
 }

 async function save(e:React.FormEvent<HTMLFormElement>){
  e.preventDefault();if(!file||!pages)return;
  const form=new FormData(e.currentTarget);
  const title=String(form.get('title')||'').trim();
  const gr=String(form.get('gr_number')||'').trim();
  const id=String(form.get('document_id')||gr).trim().toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
  const textPages=pages.filter((p:any)=>p.text?.trim());
  const conditions=String(form.get('applicable_conditions')||'').split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
  const regionCode=level==='union'?null:String(form.get('state_code')||'').trim().toUpperCase();
  const payload={document_id:id,gr_number:gr,title,department:String(form.get('department')||'').trim(),scheme_name:String(form.get('scheme_name')||'').trim(),source_name:String(form.get('source_name')||'').trim(),jurisdiction:{level,region_code:regionCode},source_url:String(form.get('source_url')||'').trim(),verified_date:String(form.get('verified_date')||'')||null,applicable_conditions:conditions,publication_date:String(form.get('publication_date')||'')||null,effective_date:String(form.get('effective_date')||'')||null,document_type:String(form.get('document_type')||'Government record'),language:String(form.get('language')||'Marathi'),original_pdf_url:String(form.get('original_pdf_url')||'').trim()||null,translation_url:String(form.get('translation_url')||'').trim()||null,page_count:pages.length,document_status:'Source pending verification',data_source:String(form.get('data_source')||'').trim(),verification_status:'Unverified',passages:textPages.map((p:any)=>({page_number:p.page_number,section:p.section||null,passage_text:p.text,extraction_status:p.extraction_status||'text_extracted'}))};
  if(!id){setError(true);setMessage('Add a GR number or document ID.');return;}
  if(!textPages.length){setError(true);setMessage('This PDF has no extractable text. Scanned-page OCR is not available, so it cannot be indexed yet.');return;}
  setBusy(true);setMessage('');setError(false);
  try{
   const response=await fetch('/api/documents/import',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
   const imported=await response.json();if(!response.ok)throw new Error(imported.detail||'Document import failed.');
   const indexResponse=await fetch(`/api/embeddings/index/${encodeURIComponent(id)}`,{method:'POST'});
   const indexed=await indexResponse.json();if(!indexResponse.ok)throw new Error(`Document saved, but Param 2 indexing failed: ${indexed.detail||'unknown error'}`);
   setMessage(`Saved as Unverified · ${imported.passages_created} passages · ${indexed.embedded_passages} embedded with Param 2. Source metadata still needs human verification.`);
   setPages(null);setFile(null);e.currentTarget.reset();onImported();
  }catch(err:any){setError(true);setMessage(err.message||'Could not save the document.');}
  finally{setBusy(false);}
 }

 return <section className="intake-card">
  <div className="intake-heading"><div className="intake-icon"><Upload size={18}/></div><div><span className="eyebrow plain">SOURCE INGESTION</span><h2>Add an official document</h2><p>Extract text locally, check the citation details, then index the passages with Param 2.</p></div><button className="intake-toggle" type="button" onClick={()=>setOpen(v=>!v)}>{open?'Close':'Upload PDF'}</button></div>
  {open&&<>
   <p className="intake-note">Use public, non-sensitive records. Extracted text is sent to the configured BharatGen Param 2 API only when you save and index. Metadata stays Unverified until a person checks the official source. Scanned pages are not OCRed.</p>
   <form onSubmit={pages?save:extract}>
    <label className="intake-file"><FileText size={16}/><span>{file?file.name:'Choose a PDF (up to 25 MB)'}</span><input type="file" accept="application/pdf,.pdf" required onChange={e=>{setFile(e.target.files?.[0]||null);setPages(null);setMessage('');setError(false);}}/></label>
    {!pages&&<button className="intake-submit" disabled={!file||busy||!!file&&file.size>25*1024*1024}>{busy?<><LoaderCircle size={15} className="spin"/> Extracting pages…</>:<>Extract text and review <ArrowRight size={15}/></>}</button>}
    {pages&&<>
     <div className="intake-grid">
      <label>GR number<input name="gr_number" required placeholder="As printed on the source"/></label>
      <label>Document ID (optional)<input name="document_id" placeholder="Defaults to GR number"/></label>
      <label className="wide">Title<input name="title" required placeholder="Exact title from official source"/></label>
      <label>Scheme name<input name="scheme_name" required placeholder="PM-KISAN, PMFBY, KCC, or exact state scheme"/></label>
      <label>Department<input name="department" required placeholder="Issuing department"/></label>
      <label>Official source name<input name="source_name" required placeholder="Issuing portal or department site"/></label>
      <label>Document type<select name="document_type"><option>Government Resolution</option><option>Government Order</option><option>Act</option><option>Circular</option><option>Notification</option><option>Other</option></select></label>
      <label>Language<select name="language" defaultValue="Marathi" required>{languages.map(l=><option key={l}>{l}</option>)}</select></label>
      <label>Jurisdiction<select value={level} onChange={e=>{const v=e.target.value;setLevel(v);setStateCode(v==='ut'?'AN':v==='union'?'':'MH')}}><option value="union">Union</option><option value="state">State</option><option value="ut">Union Territory</option></select></label>
      {level!=='union'&&<label>State / UT<select name="state_code" value={stateCode} onChange={e=>setStateCode(e.target.value)} required><option value="">Choose a {level==='state'?'state':'UT'}</option>{(level==='state'?states:uts).map(([code,name])=><option key={code} value={code}>{name} ({code})</option>)}</select></label>}
      <label>Source publication date<input type="date" name="publication_date"/></label>
      <label>Effective date (if verified)<input type="date" name="effective_date"/></label>
      <label>Verified date (leave blank until checked)<input type="date" name="verified_date"/></label>
      <label className="wide">Applicable conditions (one source-backed condition per line)<textarea name="applicable_conditions" rows={3} placeholder="Leave blank if the official source does not state conditions."/></label>
      <label className="wide">Official PDF URL (optional)<input type="url" name="original_pdf_url" placeholder="https://…"/></label>
      <label className="wide">English translation URL (optional)<input type="url" name="translation_url" placeholder="https://…"/></label>
      <label className="wide">Official HTTPS source page URL<input type="url" name="source_url" required placeholder="https://official.gov.in/…"/></label>
      <label className="wide">Data source / repository<input name="data_source" required placeholder="Official department or repository name"/></label>
     </div>
     <div className="page-preview"><b>{pages.length} source pages · {pages.filter((p:any)=>p.text?.trim()).length} with text</b><span>First extracted page: {pages.find((p:any)=>p.text?.trim())?.text?.slice(0,260)||'No extractable text'}{pages.find((p:any)=>p.text?.trim())?.text?.length>260?'…':''}</span></div>
     <button className="intake-submit" disabled={busy||!pages.some((p:any)=>p.text?.trim())}>{busy?<><LoaderCircle size={15} className="spin"/> Saving and indexing…</>:<>Save as unverified and index with Param 2 <ArrowRight size={15}/></>}</button>
    </>}
    {file&&file.size>25*1024*1024&&<div className="intake-error">This file exceeds the 25 MB upload limit.</div>}
    {message&&<div className={error?'intake-error':'intake-result'} role="status">{message}</div>}
   </form>
  </>}
 </section>;
}
