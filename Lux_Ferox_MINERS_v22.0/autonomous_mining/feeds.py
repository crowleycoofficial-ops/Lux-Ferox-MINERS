"""Automated patent feeds. Original archives retained; no web UI scraping."""
import csv, io, os, re, stat, tempfile, zipfile
from pathlib import Path
from mining.engine import sha

MAX_ARCHIVE=128*1024**2
MAX_MEMBER=24*1024**2
MAX_MEMBERS=2000
FORMATS={'.xml':'xml','.pdf':'pdf','.csv':'csv','.txt':'text'}
FEEDS={'wipo','epo','hackster','instructables','local'}

def members(name,body):
    """Yield member paths, type, content or reason; never extract to filesystem."""
    if not name.lower().endswith('.zip'):
        fmt=FORMATS.get(Path(name).suffix.lower()); yield name,fmt,body if fmt and len(body)<=MAX_MEMBER else None, '' if fmt and len(body)<=MAX_MEMBER else 'FORMAT_OR_SIZE'; return
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        infos=z.infolist()
        if len(infos)>MAX_MEMBERS or sum(i.file_size for i in infos)>256*1024**2: raise ValueError('archive expansion bound')
        for i in infos:
            if i.is_dir(): continue
            fmt=FORMATS.get(Path(i.filename).suffix.lower())
            if not fmt or i.file_size>MAX_MEMBER or i.flag_bits&1 or stat.S_ISLNK(i.external_attr>>16):
                yield i.filename,None,None,'UNSUPPORTED_MEMBER'; continue
            try:
                with z.open(i) as f: b=f.read(MAX_MEMBER+1)
                if len(b)>MAX_MEMBER: raise ValueError('oversize')
                yield i.filename,fmt,b,''
            except (RuntimeError,ValueError,zipfile.BadZipFile,NotImplementedError): yield i.filename,None,None,'MEMBER_READ_FAILED'

def sync_sftp(inbox, host, user, remote, known_hosts, key=None, max_files=4, client_factory=None):
    """Fetch completed files from a configured subscription server. Strict host keys."""
    if not 1<=max_files<=20 or not host or not user or not remote.startswith('/') or not known_hosts: raise ValueError('invalid SFTP configuration')
    if client_factory is None:
        import paramiko
        client=paramiko.SSHClient(); client.load_host_keys(known_hosts); client.set_missing_host_key_policy(paramiko.RejectPolicy())
    else: client=client_factory()
    inbox=Path(inbox); inbox.mkdir(parents=True,exist_ok=True); got=[]
    try:
        client.connect(host,username=user,key_filename=key,allow_agent=True,look_for_keys=key is None,timeout=15,banner_timeout=15,auth_timeout=15)
        with client.open_sftp() as s:
            s.get_channel().settimeout(30)
            for a in sorted(s.listdir_attr(remote),key=lambda a:a.filename):
                if len(got)>=max_files: break
                n=a.filename
                if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,199}',n) or not stat.S_ISREG(a.st_mode) or not 0<a.st_size<=MAX_ARCHIVE or Path(n).suffix.lower() not in (*FORMATS,'.zip'): continue
                dest=inbox/n; stamp=f'{a.st_size}:{a.st_mtime}'; marker=inbox/(n+'.stamp')
                if dest.is_file() and dest.stat().st_size==a.st_size and marker.is_file() and marker.read_text()==stamp: continue
                fd,tmp=tempfile.mkstemp(dir=inbox,prefix='.partial-')
                try:
                    with os.fdopen(fd,'wb') as out, s.open(remote.rstrip('/')+'/'+n,'rb') as f:
                        total=0
                        while True:
                            chunk=f.read(1024*1024)
                            if not chunk: break
                            total+=len(chunk)
                            if total>a.st_size or total>MAX_ARCHIVE: raise ValueError('remote size changed')
                            out.write(chunk)
                        out.flush(); os.fsync(out.fileno())
                    after=s.stat(remote.rstrip('/')+'/'+n)
                    if total!=a.st_size or after.st_size!=a.st_size or after.st_mtime!=a.st_mtime: raise ValueError('remote changed')
                    os.replace(tmp,dest); marker.write_text(stamp); got.append(n)
                finally:
                    if os.path.exists(tmp): os.unlink(tmp)
    finally: client.close()
    return got

BQ_SQL='''SELECT publication_number, family_id, publication_date, title_localized, abstract_localized
FROM `patents-public-data.patents.publications`
WHERE country_code = 'WO' AND publication_date BETWEEN @start AND @end
AND publication_number > @after
AND EXISTS (SELECT 1 FROM UNNEST(title_localized) AS t WHERE STRPOS(LOWER(t.text),LOWER(@term)) > 0)
ORDER BY publication_number LIMIT @limit'''

def google_wo(project, term, start, end, after='', limit=100, max_bytes=10**9):
    """Optional BigQuery route: user-controlled billing cap, parameterized query."""
    from datetime import datetime
    for d in (start,end): datetime.strptime(str(d),'%Y%m%d')
    if not project or not term.strip() or len(term)>200 or start>end or not 1<=limit<=1000 or not 1<=max_bytes<=10**12: raise ValueError('invalid query budget')
    from google.cloud import bigquery as bq
    params=[bq.ScalarQueryParameter(k,t,v) for k,t,v in [('start','INT64',start),('end','INT64',end),('after','STRING',after),('term','STRING',term),('limit','INT64',limit)]]
    c=bq.Client(project=project); cfg=bq.QueryJobConfig(query_parameters=params,maximum_bytes_billed=max_bytes,use_legacy_sql=False)
    rows=[dict(r) for r in c.query(BQ_SQL,job_config=cfg).result(timeout=120)]
    # CSV transport preserving localized metadata as JSON; no formula execution.
    import json
    out=io.StringIO(); w=csv.writer(out); w.writerow(['publication_number','family_id','publication_date','title_localized','abstract_localized'])
    for r in rows: w.writerow([r['publication_number'],r['family_id'],r['publication_date'],json.dumps([dict(x) for x in (r['title_localized'] or [])],ensure_ascii=False),json.dumps([dict(x) for x in (r['abstract_localized'] or [])],ensure_ascii=False)])
    return out.getvalue().encode(), rows[-1]['publication_number'] if rows else after, len(rows)
