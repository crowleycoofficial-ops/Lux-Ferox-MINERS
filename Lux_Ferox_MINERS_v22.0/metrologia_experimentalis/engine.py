from fractions import Fraction as F

def calibrate(points):
    if len(points)!=2: raise ValueError('two reference points required')
    (x,y),(z,w)=[tuple(map(F,p)) for p in points]
    if z==x or w<=y or z<x: raise ValueError('invalid calibration span')
    return (w-y)/(z-x), y-x*(w-y)/(z-x)

def correct(raw,coeff,span,resolution,drift):
    raw,resolution,drift=map(F,(raw,resolution,drift)); a,b=coeff
    if resolution<=0 or drift<0 or a<=0: raise ValueError('invalid instrument')
    if not span[0]<=raw<=span[1]: return {'status':'out_of_range'}
    return {'status':'in_range','value':a*raw+b,'resolution_bound':a*resolution/2,'drift_bound':drift}

def run():
    rows=[]
    for slope in (F(1),F(11,10)):
      for offset in (-2,2):
       c=calibrate([(0,offset),(100,100*slope+offset)])
       for raw in (-1,0,50,100,101):
        rows.append({'slope':str(slope),'offset':offset,'raw':raw,**{k:str(v) if isinstance(v,F) else v for k,v in correct(raw,c,(0,100),1, F(1,2)).items()}})
    return {'schema':'metrologia184.v1','provenance':'synthetic','rows':rows}
