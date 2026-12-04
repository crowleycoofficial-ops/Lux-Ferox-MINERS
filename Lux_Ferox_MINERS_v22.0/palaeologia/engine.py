"""Masked synthetic decorative motif observations; no inference of real cultural ancestry."""
from nidus_ferox.engine import require,sha
N=6
TEMPLATES={name:tuple(tuple(int(f(x,y)) for x in range(N)) for y in range(N)) for name,f in [('horizontal',lambda x,y:y%2==0),('vertical',lambda x,y:x%2==0),('grid',lambda x,y:x%2==0 and y%2==0),('checker',lambda x,y:(x+y)%2==0)]}
VISIBLE=((0,0),(0,1),(1,1),(2,2),(2,3),(3,3))

def masked(name,visible):
    require(name in TEMPLATES,'unknown template')
    require(len(set(visible))==len(visible) and all(type(x) is int and type(y) is int and 0<=x<N and 0<=y<N for x,y in visible),'bad mask')
    return [[TEMPLATES[name][y][x] if (x,y) in visible else None for x in range(N)] for y in range(N)]

def candidates(image):
    require(isinstance(image,list) and len(image)==N and all(isinstance(row,list) and len(row)==N for row in image),'shape')
    require(all(v is None or (type(v) is int and v in (0,1)) for row in image for v in row),'pixel')
    return sorted(name for name,template in TEMPLATES.items() if all(v is None or v==template[y][x] for y,row in enumerate(image) for x,v in enumerate(row)))

def run():
    # Two distinct fictional fragments with the same surviving pattern. Dates are fictional age intervals.
    observations=[{'id':i,'age_bp':age,'pixels':masked(name,VISIBLE)} for i,age,name in [('A',[20000,21000],'horizontal'),('B',[18000,19000],'grid')]]
    for o in observations:
        o['candidates']=candidates(o['pixels']);o['observation_sha256']=sha(o['pixels'])
    return {'schema':'palaeologia.report.v1','synthetic':True,'observations':observations,'template_names':sorted(TEMPLATES),'missing_pixel_semantics':'UNKNOWN_NOT_ABSENT','date_semantics':'fictional years before present, not measured','historical_link':'NOT_ESTABLISHED','residues':[{'kind':'MASKED_PATTERN_AMBIGUITY','fragment':o['id'],'candidates':o['candidates']} for o in observations]}
