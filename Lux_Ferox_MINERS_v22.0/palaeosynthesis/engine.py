from nidus_ferox.engine import sha,require
from rupestris_vision import engine as vision
from cognitio_historica import engine as cog
from validatio.campaign import run as historical,P as HP

def run():
    old=historical(HP);v=vision.run();c=cog.run()
    return {'schema':'palaeosynthesis.report.v1','historical_campaign_sha256':sha(old),'vision_sha256':sha(v),'cognition_sha256':sha(c),'observations':{'synthetic_correct':v['correct'],'synthetic_total':len(v['rows']),'negative_control_unclassified':v['negative_control']['candidate'] is None,'real_images_analyzed':v['real_images_analyzed']},'claims':[{'id':'PS57-01','status':'SUPPORTED' if c['match_event_nonidentifiable'] else 'CONTRADICTED','scope':'equal match rates in the toy distributions'},{'id':'PS57-02','status':'CONTRADICTED' if not c['full_joint_equal'] else 'SUPPORTED','scope':'the two equal-rate models have identical full joint distributions'},{'id':'PS57-03','status':'NOT_ESTABLISHED','scope':'historical cultural transmission or neural origin from geometric resemblance alone'}],'physical_validation':False,'historical_validation':False,'residues':v['residues']+c['residues']}
