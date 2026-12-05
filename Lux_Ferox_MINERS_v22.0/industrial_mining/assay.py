"""Document characterization, not scientific validation. No OCR or code execution."""
import csv, io, json, re, sys, subprocess, resource, tempfile, contextlib
from pathlib import Path
from mining.engine import canon,sha
from deep_mining.adapters import xml
VERSION='assay.v1'
MAX_TEXT=2_000_000

def clean(el): return ' '.join(' '.join(el.itertext()).split())[:10000]
def extract(fmt,b):
    out={'format':fmt,'text':'','tables':[],'equations':[],'figures':[],'residues':[],'status':'EXTRACTED_UNVERIFIED'}
    if fmt=='xml':
        root=xml(b); nodes=list(root.iter())
        text=' '.join(root.itertext()); out['text']=text[:MAX_TEXT]
        if len(text)>MAX_TEXT: out['residues'].append({'reason':'TEXT_LIMIT'})
        for i,e in enumerate(nodes):
            tag=e.tag.split('}')[-1]; loc={'element_index':i,'xml_id':e.get('id','')}
            if tag=='table':
                rows=[[clean(c) for c in r if c.tag.split('}')[-1] in ('td','th')] for r in e.iter() if r.tag.split('}')[-1]=='tr']
                out['tables'].append({**loc,'rows':rows[:200]})
                if len(rows)>200: out['residues'].append({'reason':'TABLE_TRUNCATED',**loc})
            elif tag in ('disp-formula','inline-formula'):
                import xml.etree.ElementTree as ET
                out['equations'].append({**loc,'representation':'source_xml','value':ET.tostring(e,encoding='unicode')[:20000]})
            elif tag in ('fig','supplementary-material'):
                out['figures'].append({**loc,'kind':tag,'caption':clean(e),'references':[v for c in e.iter() for k,v in c.attrib.items() if k.split('}')[-1]=='href'][:100]})
    elif fmt=='csv':
        text=b.decode('utf-8-sig'); out['text']=text[:MAX_TEXT]; rows=[]
        if len(text)>MAX_TEXT: out['residues'].append({'reason':'TEXT_LIMIT'})
        for i,r in enumerate(csv.reader(io.StringIO(text))):
            if i>=1000: out['residues'].append({'reason':'CSV_ROWS_TRUNCATED'}); break
            if len(r)>200 or any(len(c)>10000 for c in r[:200]): out['residues'].append({'reason':'CSV_CELL_LIMIT','row':i+1})
            rows.append([c[:10000] for c in r[:200]])
        out['tables']=[{'rows':rows,'representation':'csv'}]
    elif fmt=='text':
        text=b.decode('utf-8'); out['text']=text[:MAX_TEXT]
        if len(text)>MAX_TEXT: out['residues'].append({'reason':'TEXT_LIMIT'})
    elif fmt=='pdf':
        import fitz
        if not b.startswith(b'%PDF-'): raise ValueError('not PDF')
        with fitz.open(stream=b,filetype='pdf') as d:
            if d.needs_pass: raise ValueError('encrypted PDF')
            texts=[]; out['pages']=[]
            for i,p in enumerate(d):
                if i>=100: out['residues'].append({'reason':'PAGE_LIMIT','first_unprocessed_page':i+1}); break
                text=p.get_text(sort=True); texts.append(text[:100000]); out['pages'].append({'page':i+1,'text':text[:100000]})
                if len(text)>100000: out['residues'].append({'reason':'PAGE_TEXT_LIMIT','page':i+1})
                if not text.strip(): out['residues'].append({'page':i+1,'reason':'NO_TEXT_OCR_REQUIRED'})
                for line in text.splitlines():
                    if re.search(r'[=≈≤≥∑∫√]',line) and len(line)<500: out['equations'].append({'page':i+1,'representation':'heuristic_text_candidate','value':line})
                for x in p.get_image_info()[:100]: out['figures'].append({'page':i+1,'kind':'embedded_image','bbox':list(x['bbox']),'width':x['width'],'height':x['height']})
                if hasattr(p,'find_tables'):
                    try:
                        for t in p.find_tables().tables[:20]: out['tables'].append({'page':i+1,'bbox':list(t.bbox),'rows':t.extract()[:200],'representation':'heuristic_layout'})
                    except Exception: out['residues'].append({'page':i+1,'reason':'TABLE_EXTRACTION_ERROR'})
                if sum(map(len,texts))>=MAX_TEXT: out['residues'].append({'reason':'TEXT_LIMIT','page':i+1}); break
            out['text']='\n'.join(texts)[:MAX_TEXT]
    else: raise ValueError('unsupported format')
    for key in ('tables','equations','figures','residues'):
        if len(out[key])>1000: out[key]=out[key][:1000]; out['truncated']=True
    if not out['text'].strip(): out['residues'].append({'reason':'EMPTY_TEXT'})
    if out['residues'] or out.get('truncated'): out['status']='PARTIAL_UNVERIFIED'
    return out

def _limits():
    resource.setrlimit(resource.RLIMIT_CPU,(20,20)); resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3)); resource.setrlimit(resource.RLIMIT_FSIZE,(32*1024**2,32*1024**2))
def isolated(fmt,path):
    # Local subprocess, bounded resources, no URL following. Not a security sandbox.
    with tempfile.TemporaryFile() as f:
        subprocess.run([sys.executable,'-m','industrial_mining.assay',fmt,str(path)],stdout=f,stderr=subprocess.DEVNULL,timeout=30,check=True,preexec_fn=_limits)
        f.seek(0); return json.loads(f.read(32*1024**2))
def characterize(engine,did):
    row=engine.db.execute('SELECT * FROM documents WHERE id=?',(did,)).fetchone()
    if not row: raise ValueError('unknown document')
    path=engine.blobs/row['hash']; b=path.read_bytes()
    if sha(b)!=row['hash']: raise ValueError('corrupt source blob')
    try: result=isolated(row['format'],path)
    except (Exception,) as e: result={'status':'FAILED','text':'','residues':[{'reason':type(e).__name__}]}
    result.update({'schema':VERSION,'source_sha256':row['hash'],'document':did,'license':row['license'],'locator':row['locator']})
    route='ore' if result['status']=='EXTRACTED_UNVERIFIED' else 'tailings' if result['status']=='FAILED' or not result['text'].strip() else 'mixed'
    aid=sha(canon([did,VERSION,result]).encode())
    with engine.lock(),engine.db:
        h=engine.put(canon(result).encode()); cur=engine.db.execute('INSERT OR IGNORE INTO assays VALUES(?,?,?,?,?)',(aid,did,VERSION,h,route))
        if cur.rowcount and result['text']: engine.db.execute('INSERT INTO assay_index VALUES(?,?)',(aid,result['text']))
    return {'id':aid,'hash':h,'route':route,'status':result['status']}
if __name__=='__main__':
    try:
        with contextlib.redirect_stdout(sys.stderr):
            result=extract(sys.argv[1],Path(sys.argv[2]).read_bytes())
        print(canon(result))
    except Exception: sys.exit(1)
