"""Synthetic civil ventilation concepts; not engineering specifications."""
from itertools import product
# flow m3/h, W, grams, EUR, width mm, voltage V, fastener tool
FANS={'A':(60,40,500,60,80,24,'driver'),'B':(90,55,700,85,100,24,'driver'),'C':(120,90,1000,100,120,48,'driver')}
# voltage, power available to fans W, count, own W, grams, EUR
CONTROLLERS={'c24small':(24,120,2,5,200,40),'c24large':(24,240,3,10,350,70),'c48':(48,200,3,10,400,80)}
# internal width mm, flow cap m3/h, grams, EUR, material g, tool
HOUSINGS={'compact':(200,150,1000,50,1000,'driver'),'wide':(360,300,1500,80,1500,'driver')}
def concept(f,n,c,h):
    if f not in FANS or c not in CONTROLLERS or h not in HOUSINGS or type(n) is not int or n not in (1,2,3): raise ValueError('unknown concept')
    q,w,m,p,width,v,_=FANS[f]; cv,cp,cn,cw,cm,cc=CONTROLLERS[c]; hw,hq,hm,hc,material,_=HOUSINGS[h]
    reasons=[]
    if v!=cv: reasons.append('voltage')
    if n*w>cp: reasons.append('controller_power')
    if n>cn: reasons.append('controller_count')
    if n*width>hw: reasons.append('envelope')
    return {'id':f'{f}-{n}-{c}-{h}','fan':f,'count':n,'controller':c,'housing':h,'compatible':not reasons,'interface_rejections':reasons,'flow_m3h':min(n*q,hq) if not reasons else None,'power_w':n*w+cw,'mass_g':n*m+cm+hm,'cost_eur':n*p+cc+hc,'housing_material_g':material,'replacement_mass_g':m,'tools':['driver'],'repairable_in_model':True,'verification_plan':['flow','power','mounting','replacement']}
def generate(): return [concept(*x) for x in product(FANS,(1,2,3),CONTROLLERS,HOUSINGS)]
