"""Bounded offline geometric image descriptors. No historical classification claim."""
from pathlib import Path
import hashlib,io
import numpy as np
from PIL import Image
from scipy import ndimage
from nidus_ferox.engine import require,sha
N=48
NAMES=('ring','cross','stripes')

def template(name):
    require(name in NAMES,'unknown motif')
    y,x=np.indices((N,N)); x=x-23.5;y=y-23.5
    if name=='ring':return (x*x+y*y>=10**2)&(x*x+y*y<=15**2)
    if name=='cross':return ((abs(x)<3)&(abs(y)<17))|((abs(y)<3)&(abs(x)<17))
    return (abs(x)<17)&(abs(y)<17)&((np.floor((y+17)/6).astype(int)%2)==0)

def describe(rgb,visible=None):
    require(isinstance(rgb,np.ndarray) and rgb.ndim==3 and rgb.shape[2]==3 and rgb.dtype==np.uint8,'RGB uint8 required')
    h,w,_=rgb.shape;require(1<=h<=2048 and 1<=w<=2048,'image bounds')
    if visible is None:visible=np.ones((h,w),dtype=bool)
    require(isinstance(visible,np.ndarray) and visible.shape==(h,w) and visible.dtype==bool and bool(visible.any()),'invalid visibility mask')
    # Heuristic candidate pixels only, not chemically identified pigment.
    a=rgb.astype(np.int16);score=a[:,:,0]-np.maximum(a[:,:,1],a[:,:,2]);mask=(score>=45)&visible
    lab,count=ndimage.label(mask); sizes=np.bincount(lab.ravel())[1:]; edges=mask&~ndimage.binary_erosion(mask)
    # Edges touching missing pixels cannot be considered observed boundaries.
    known_neighborhood=ndimage.binary_erosion(visible,border_value=0)
    return {'shape':[h,w],'visible_pixels':int(visible.sum()),'candidate_pixels':int(mask.sum()),'candidate_fraction':float(mask.sum()/visible.sum()),'components_4':int(count),'largest_component':int(sizes.max()) if sizes.size else 0,'interior_edge_pixels':int((edges&known_neighborhood).sum()),'mask_sha256':hashlib.sha256(mask.tobytes()).hexdigest(),'mask':mask}

def compare(mask,visible):
    require(mask.shape==visible.shape==(N,N) and mask.dtype==visible.dtype==bool and visible.any(),'template comparison requires visible 48x48 mask')
    scores={}
    for name in NAMES:
        best=0.
        for k in range(4):
            t=np.rot90(template(name),k)&visible; m=mask&visible; union=(m|t).sum()
            best=max(best,float((m&t).sum()/union) if union else 1.)
        scores[name]=best
    ranking=sorted(scores,key=lambda k:(-scores[k],k)); best=ranking[0]
    return {'iou':scores,'candidate':best if scores[best]>=.65 and scores[best]-scores[ranking[1]]>=.10 else None,'margin':scores[best]-scores[ranking[1]]}

def specimen(name,seed,occlusion=False):
    rng=np.random.default_rng(seed);truth=np.rot90(template(name),seed%4)
    noise=rng.integers(-20,21,size=(N,N,3));base=np.where(truth[:,:,None],np.array([170,65,50]),np.array([153,144,133]));rgb=np.clip(base+noise,0,255).astype(np.uint8)
    visible=np.ones((N,N),dtype=bool)
    if occlusion:visible[:,:12]=False;rgb[:,:12]=[170,65,50] # occluded pixels deliberately misleading
    return rgb,visible,truth

def run():
    rows=[]
    for name in NAMES:
        for seed in range(4):
            rgb,vis,truth=specimen(name,seed,seed%2==1);d=describe(rgb,vis);m=d.pop('mask');c=compare(m,vis)
            rows.append({'id':f'{name}-{seed}','truth':name,'occluded':seed%2==1,'image_sha256':hashlib.sha256(rgb.tobytes()).hexdigest(),'descriptors':d,'comparison':c,'observed_mask_exact':bool(np.array_equal(m,truth&vis)),'false_positive_pixels':int((m&~truth&vis).sum()),'false_negative_pixels':int((~m&truth&vis).sum()),'segmentation_iou':float((m&truth&vis).sum()/((m|truth)&vis).sum())})
    # Negative control: no pigment candidates; no forced assignment.
    rgb=np.full((N,N,3),140,dtype=np.uint8);v=np.ones((N,N),bool);d=describe(rgb,v);m=d.pop('mask');negative=compare(m,v)
    return {'schema':'rupestris_vision.report.v1','synthetic':True,'rows':rows,'correct':sum(r['comparison']['candidate']==r['truth'] for r in rows),'negative_control':negative,'segmentation_exact_cases':sum(r['observed_mask_exact'] for r in rows),'minimum_segmentation_iou':min(r['segmentation_iou'] for r in rows),'false_positive_pixels_total':sum(r['false_positive_pixels'] for r in rows),'false_negative_pixels_total':sum(r['false_negative_pixels'] for r in rows),'real_images_analyzed':0,'residues':[{'kind':'NO_REAL_IMAGE_BYTES','scope':'public sources indexed; binary download unavailable in build environment'},{'kind':'SEGMENTATION_FALSE_POSITIVES','scope':'synthetic RGB background noise produces candidate pixels; classification accuracy does not imply perfect segmentation'},{'kind':'COLOR_NOT_PIGMENT_IDENTITY','scope':'RGB segmentation is not chemical or archaeological authentication'}]}

def analyze_file(path):
    p=Path(path);require(p.is_file() and p.stat().st_size<=16*1024*1024,'local file size limit')
    raw=p.read_bytes()
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format in ('PNG','JPEG') and 1<=im.width<=2048 and 1<=im.height<=2048,'PNG/JPEG max 2048 pixels per axis')
        rgb=np.array(im.convert('RGB'))
    d=describe(rgb);d.pop('mask')
    return {'schema':'rupestris_vision.local.v1','source_sha256':hashlib.sha256(raw).hexdigest(),'descriptors':d,'historical_inference':'NOT_ESTABLISHED','visibility':'all pixels assumed observable; not archaeological annotation'}
