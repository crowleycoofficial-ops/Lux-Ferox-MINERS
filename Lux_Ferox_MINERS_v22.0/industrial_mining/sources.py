"""Fixed endpoints. Bibliographic proxies are NOT direct site adapters."""
from urllib.parse import urlencode, urlsplit
from deep_mining.adapters import BASE, url_for, parse, xml, record

EXTRA = {'epo': ('ops.epo.org', 10), 'nvidia': ('api.crossref.org', 3), 'siggraph': ('api.crossref.org', 3)}
MANUAL = {'wipo':'https://www.wipo.int/en/web/patentscope/data/index','hackster':'https://www.hackster.io/','instructables':'https://www.instructables.com/'}
ACTIVE = tuple(BASE) + tuple(EXTRA)

def group(source):
    return EXTRA[source][0] if source in EXTRA else urlsplit(BASE[source][0]).hostname

def interval(source):
    return EXTRA[source][1] if source in EXTRA else BASE[source][1]

def request_url(source, query, n, page, cursor=None):
    if source not in ACTIVE or not isinstance(query,str) or not query.strip() or len(query)>500 or not 1<=n<=25 or not 1<=page<=20:
        raise ValueError('invalid search bounds')
    if source=='epo':
        return 'https://ops.epo.org/3.2/rest-services/published-data/search/biblio?'+urlencode({'q':query,'Range':f'{(page-1)*n+1}-{page*n}'})
    if source in ('nvidia','siggraph'):
        key='query.affiliation' if source=='nvidia' else 'query.container-title'
        return 'https://api.crossref.org/works?'+urlencode({'query':query,key:'NVIDIA' if source=='nvidia' else 'SIGGRAPH','rows':n,'offset':(page-1)*n})
    return url_for(source,query,n,page,cursor)

def decode(source, body):
    if source=='epo':
        root=xml(body)
        if root.tag.split('}')[-1]!='world-patent-data': raise ValueError('unexpected OPS XML')
        rows=[]
        for i,e in enumerate(root.findall('.//{*}exchange-document')):
            ident=''.join(e.get(k,'') for k in ('country','doc-number','kind'))
            title=e.findtext('.//{*}invention-title','')
            abstract=' '.join(' '.join(a.itertext()) for a in e.findall('.//{*}abstract'))
            from urllib.parse import quote
            rows.append(record(title,'https://worldwide.espacenet.com/patent/search?q='+quote('pn='+ident,safe='') if ident else '',f'/exchange-document/{i}',ident,abstract=abstract))
        if not rows and root.find('.//{*}biblio-search') is None: raise ValueError('missing OPS search response')
        return rows,None
    rows,cursor=parse('crossref' if source in ('nvidia','siggraph') else source,body)
    if source in ('nvidia','siggraph'):
        for r in rows: r['discovery']='BIBLIOGRAPHIC_CANDIDATE_CROSSREF'; r['status']='METADATA_ONLY'
    return rows,cursor
