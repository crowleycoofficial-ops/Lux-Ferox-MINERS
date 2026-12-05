"""Fixed documentary checklist for the civil insulation example; not a legal decision engine."""
from fractions import Fraction as F
from praxis.engine import VARIANTS
from maturitas_technologica.engine import LEGAL
DATE='2026-12-04'
REFERENCES=(
 {'id':'EU-CPR','kind':'regulation','source':LEGAL[0]['source'],'reference':'2024/3110 arts 95–96','note':'General application 2026-01-08; exceptions and product-specific transitions.','required':['product identity','intended use','applicable specification','performance and conformity documentation']},
 {'id':'EU-EPBD','kind':'directive','source':LEGAL[1]['source'],'reference':'2024/1275 art 35','note':'Main transposition deadline 2026-05-29; national implementation and scope must be checked.','required':['national implementing provisions','building classification','renovation scope']},
 {'id':'FR-THERMAL','kind':'national order','source':'https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000035302635/2026-05-25','reference':'Arrêté du 3 mai 2007, art 3 (version en vigueur depuis 2023-01-01)','note':'External wall minimum total R: 3.2 in H1/H2 and H3 above 800 m; 2.2 in H3 below 800 m, within scope. Annex II defines R.','required':['scope and exceptions','climatic zone and altitude','regulatory R calculation per annex II','actual product and assembly']},
 {'id':'FR-URBAN','kind':'official administrative guidance','source':'https://www.service-public.gouv.fr/particuliers/vosdroits/F37924','reference':'Service Public, isolation thermique par extérieur','note':'Check local planning rules and applicable permission for external insulation.','required':['site and local plan','interior/exterior work','heritage and property status','applicable permission']},
 {'id':'PROJECT-TECH','kind':'unresolved project-specific checklist','source':None,'reference':'Not a claimed legal provision','note':'Identify applicable fire, moisture, installation and durability requirements with competent professionals.','required':['assembly specifications','fire and moisture assessment','installation and durability evidence']},
)
def run():
    refs=[{**r,'consulted':DATE if r['source'] else None,'applicability':'UNDETERMINED','evidence_status':'MISSING'} for r in REFERENCES]
    # Reciprocal of simulated U is NOT the regulatory R under Annex II.
    screen={v:{'u_simulated':str(u),'reciprocal_u_proxy':str(1/u),'comparison_to_3_2_proxy_only':1/u>=F(16,5),'comparison_to_2_2_proxy_only':1/u>=F(11,5),'legal_status':'UNDETERMINED'} for v,(u,_,_) in VARIANTS.items()}
    return {'schema':'lex154.v1','jurisdiction_example':'EU / France; hypothetical site unspecified','references':refs,'thermal_proxy':screen,'certification':False,'legal_approval':False,'note':'No assumption that reciprocal simulated U equals statutory R; no compliance conclusion. Missing evidence is not a legal violation.'}
