"""Lot 153: evidence ledger for a fixed synthetic civil project; no automatic approvals."""
from fractions import Fraction as F
from praxis.engine import run as praxis, VARIANTS
from metrologia_ii.engine import run as metro
from autocorrectio.engine import digest
LEGAL=(
 {'id':'EU-CPR','jurisdiction':'EU','source':'https://eur-lex.europa.eu/eli/reg/2024/3110/oj?locale=fr','instrument':'Regulation (EU) 2024/3110 of 27 November 2024','checked_date':'2026-12-04','scope':'marketing of construction products; applicable product-specific specifications and transitional rules to be determined','applicability':'UNDETERMINED','evidence_needed':'actual product, intended use, applicable technical specifications and relevant performance/conformity documentation','status':'UNRESOLVED'},
 {'id':'EU-EPBD','jurisdiction':'EU / relevant Member State','source':'https://eur-lex.europa.eu/eli/dir/2024/1275/oj?locale=fr','instrument':'Directive (EU) 2024/1275 of 24 April 2024','checked_date':'2026-12-04','scope':'energy performance of buildings; national implementing rules and project scope to be determined','applicability':'UNDETERMINED','evidence_needed':'project location, building category, work scope and applicable national provisions','status':'UNRESOLVED'},
 {'id':'LOCAL','jurisdiction':'project site not selected','source':None,'instrument':None,'checked_date':None,'scope':'site-specific permissions, fire, moisture and installation requirements to be assessed by qualified parties','applicability':'UNDETERMINED','evidence_needed':'site, actual product, applicable rules, professional review','status':'UNRESOLVED'},
)
# Synthetic counterexamples to a composite score masking a failed or missing gate.
def disposition(gates):
    if set(gates)!={'numerical','physical','legal','financial','owner'} or any(x not in ('PASS','FAIL','UNKNOWN') for x in gates.values()):raise ValueError('invalid gate vector')
    if 'FAIL' in gates.values():return 'REVIEW_FAILED_CRITERION'
    if 'UNKNOWN' in gates.values():return 'EVIDENCE_MISSING'
    return 'ALL_DECLARED_GATES_SATISFIED_NOT_AUTHORIZATION'

def run(prior):
    if prior.get('schema')!='epistemologia.campaign150.v1':raise ValueError('prior report schema')
    a=praxis();b=metro();dossiers={}
    for v in VARIANTS:
        central=a['rows'][v]['central']; stress=a['rows'][v]['adverse']; bound=b['conservative_finance_nominal_bounds'][v]['central']
        numeric=b['reductions']['nominal'][v]['status']=='SYNTHETIC_TARGET_MET'
        gates={'numerical':'PASS' if numeric else 'FAIL','physical':'UNKNOWN','legal':'UNKNOWN','financial':'UNKNOWN','owner':'UNKNOWN'}
        dossiers[v]={'evidence':{'numerical':'synthetic exact rational heat model and bounded synthetic observations','physical':'no material specimen, calibration or site measurements','legal':'unresolved applicability; see legal register','financial':'hypothetical project cashflows; no credit offer or verified costs','owner':'no identified project owner or approval'},'gates':gates,'disposition':disposition(gates),'simulation_economic_screen':{'central_npv_positive':central['npv_positive'],'central_dscr_target_met':central['dscr_target_met'],'adverse_npv_positive':stress['npv_positive'],'adverse_dscr_target_met':stress['dscr_target_met'],'central_conservative_npv_positive':bound['npv_positive'],'central_conservative_dscr_target_met':bound['dscr_target_met']},'stakeholder_questions':{'scientific_reviewer':'Is the predicted U supported by calibrated measurements and a documented uncertainty budget?','technical_owner':'What are installation, moisture, fire, durability and maintenance requirements?','competent_authority':'Which actual provisions apply to the location, product and use?','lender':'What are verified capital costs, savings, downside cash flows and actual credit terms?','beneficiary':'What measurable service improvement and costs will the project deliver?'},'source_sha256':{'praxis':digest(a['rows'][v]),'metrology':digest({p:b['reductions'][p][v] for p in b['reductions']})}}
    base={k:'PASS' for k in ('numerical','physical','legal','financial','owner')};controls=[]
    for k in base:
        for s in ('FAIL','UNKNOWN'):
            g={**base,k:s};controls.append({'gates':g,'decision':disposition(g)})
    return {'schema':'praxis.campaign153.v1','praxis':a,'metrologia_ii':b,'maturitas_technologica':{'schema':'maturitas153.v1','prior_sha256':digest(prior),'legal_register':list(LEGAL),'dossiers':dossiers,'negative_controls':controls,'physical_validation':False,'real_approval':False,'residues':['A positive ROI does not establish liquidity or debt coverage.','Synthetic intervals cannot certify a real measurement or material.','Legal applicability and third-party approval require project-specific evidence.','A numerical improvement does not substitute for a missing requirement.']}}
