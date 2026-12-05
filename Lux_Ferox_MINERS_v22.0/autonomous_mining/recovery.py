"""Deterministic reuse of partial assay data; optional bounded OCR worker."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
from mining.engine import sha

def ocr_pages(path,pages):
    import fitz
    result=[]
    with fitz.open(str(path),filetype='pdf') as d:
        for n in pages[:3]:
            if not 1<=n<=len(d): continue
            p=d[n-1]; scale=min(2.0,1800/max(p.rect.width,p.rect.height,1)); pix=p.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
            with tempfile.TemporaryFile() as output:
                try:
                    subprocess.run(['tesseract','stdin','stdout','-l','eng+fra'],input=pix.tobytes('png'),stdout=output,stderr=subprocess.DEVNULL,timeout=12,check=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'})
                    output.seek(0); text=output.read(100001).decode('utf-8',errors='replace')[:100000]
                    result.append({'page':n,'text':text,'status':'OCR_UNVERIFIED'})
                except (OSError,subprocess.SubprocessError): result.append({'page':n,'status':'OCR_FAILED','text':''})
    return result

def recover_assay(data,fmt,path,ocr=False):
    path=Path(path); expected=data.get('source_sha256'); actual=sha(path.read_bytes())
    if expected!=actual: return {'state':'INTEGRITY_ERROR','candidates':[],'ocr':[]}
    candidates=[]
    for kind in ('tables','equations','figures'):
        for i,value in enumerate(data.get(kind,[])[:20]):
            candidates.append({'kind':kind,'pointer':f'/{kind}/{i}','value':value,'status':'EXTRACTED_UNVERIFIED'})
    # Alternative decoding: BOM-aware UTF-16 only, no speculative encoding conversion.
    if fmt in ('text','csv') and not data.get('text'):
        b=path.read_bytes()
        if b.startswith((b'\xff\xfe',b'\xfe\xff')):
            try: candidates.append({'kind':'text','pointer':'raw:UTF-16-BOM','value':b.decode('utf-16')[:100000],'status':'EXTRACTED_UNVERIFIED'})
            except UnicodeError: pass
    pages=[r['page'] for r in data.get('residues',[]) if r.get('reason')=='NO_TEXT_OCR_REQUIRED' and isinstance(r.get('page'),int)]
    out=[]; error=None
    if ocr and fmt=='pdf' and pages:
        from industrial_mining.assay import _limits
        try:
            with tempfile.TemporaryFile() as f:
                subprocess.run([sys.executable,'-m','autonomous_mining.recovery',str(path),json.dumps(pages[:3])],stdout=f,stderr=subprocess.DEVNULL,timeout=45,check=True,preexec_fn=_limits)
                f.seek(0); out=json.loads(f.read(4*1024**2))
        except (OSError,ValueError,subprocess.SubprocessError) as e: error=type(e).__name__
    return {'state':'CANDIDATES_RECOVERED' if candidates or any(x.get('text','').strip() for x in out) else 'RETAINED','candidates':candidates,'ocr':out,'ocr_error':error,'remaining_reasons':data.get('residues',[]),'status':'UNVERIFIED'}

if __name__=='__main__': print(json.dumps(ocr_pages(Path(sys.argv[1]),json.loads(sys.argv[2])),ensure_ascii=False))
