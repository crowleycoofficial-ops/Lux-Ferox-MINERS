"""Fixed public metadata adapters. No URL from retrieved data is followed."""
from urllib.parse import urlencode
SOURCES = {
 'crossref': {'url':'https://api.crossref.org/works','interval':2,'docs':'https://www.crossref.org/documentation/retrieve-metadata/rest-api/'},
 'openalex': {'url':'https://api.openalex.org/works','interval':2,'docs':'https://help.openalex.org/api/'},
 'zenodo': {'url':'https://zenodo.org/api/records','interval':3,'docs':'https://developers.zenodo.org/'},
}
def url_for(source, query, limit):
    if source not in SOURCES or not isinstance(query,str) or not query.strip() or len(query)>500 or not 1<=limit<=25: raise ValueError('invalid source/query/limit')
    args={'crossref':{'query':query,'rows':limit},'openalex':{'search':query,'per_page':limit},'zenodo':{'q':query,'size':limit}}[source]
    return SOURCES[source]['url']+'?'+urlencode(args)
def parse(source, data):
    if source=='crossref': rows=data['message']['items']
    elif source=='openalex': rows=data['results']
    elif source=='zenodo': rows=data['hits']['hits']
    else: raise ValueError('unknown source')
    if not isinstance(rows,list): raise ValueError('invalid results')
    for i,r in enumerate(rows):
        if not isinstance(r,dict): raise ValueError('invalid record')
        if source=='crossref':
            titles=r.get('title') or []; title=titles[0] if isinstance(titles,list) else ''; ident=r.get('DOI'); locator='https://doi.org/'+ident if isinstance(ident,str) and ident else r.get('URL'); pointer=f'/message/items/{i}'
        elif source=='openalex': title=r.get('display_name') or r.get('title'); locator=r.get('doi') or r.get('id'); pointer=f'/results/{i}'
        else:
            meta=r.get('metadata') or {}; title=meta.get('title'); locator=r.get('doi_url') or ('https://zenodo.org/records/'+str(r['id']) if 'id' in r else None); pointer=f'/hits/hits/{i}'
        yield {'title':title if isinstance(title,str) else '', 'locator':locator if isinstance(locator,str) else '', 'pointer':pointer, 'route':'ore' if isinstance(title,str) and title.strip() and isinstance(locator,str) and locator.startswith('https://') else 'tailings', 'reason':'metadata only; not scientific evidence' if title and locator else 'incomplete metadata; retain for reprocessing'}
