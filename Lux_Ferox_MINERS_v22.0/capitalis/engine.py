"""Fixed civil project cash-flow benchmark. Exact arithmetic; no credit applications."""
from fractions import Fraction as F
from praxis.engine import VARIANTS,SCENARIOS,finance,annuity,DISCOUNT,LIFE,DEBT_RATE,DSCR_TARGET
from metrologia_ii.engine import run as metro
PLANS={'cash':(F(0),0),'60pct_7yr':(F(3,5),7),'60pct_12yr':(F(3,5),12),'80pct_7yr':(F(4,5),7)}
def cashflow(variant,scenario,basis,plan):
    if basis not in ('nominal','conservative'):raise ValueError('unknown basis')
    du=None if basis=='nominal' else F(metro()['reductions']['nominal'][variant]['delta_u_lower'])
    row=finance(variant,scenario,du);capex=F(row['capex_eur']);net=F(row['annual_net_eur']);fraction,years=PLANS[plan];loan=capex*fraction;equity=capex-loan
    payment=loan/annuity(DEBT_RATE,years) if years else F(0)
    balance=loan;cum=F(0);lowest=F(0);schedule=[];interest_total=F(0)
    for t in range(1,LIFE+1):
        interest=balance*DEBT_RATE;service=payment if t<=years else F(0);principal=service-interest;balance-=principal;interest_total+=interest;after=net-service;cum+=after;lowest=min(lowest,cum)
        schedule.append({'year':t,'interest':str(interest),'principal':str(principal),'balance':str(balance),'service':str(service),'net_after_debt':str(after),'cumulative_after_initial_equity':str(cum)})
    assert balance==0 and sum(F(s['principal']) for s in schedule)==loan
    npv=-equity+sum(F(s['net_after_debt'])/(1+DISCOUNT)**s['year'] for s in schedule)
    reserve=-lowest;dscr=net/payment if payment else None
    assert cum==LIFE*net-loan-interest_total
    return {'variant':variant,'scenario':scenario,'basis':basis,'plan':plan,'capex':str(capex),'annual_net':str(net),'unlevered_npv':row['npv_eur'],'initial_equity':str(equity),'loan':str(loan),'annual_debt_service':str(payment),'interest_total':str(interest_total),'dscr':str(dscr) if dscr is not None else None,'dscr_target_met':dscr>=DSCR_TARGET if dscr is not None else None,'minimum_additional_reserve':str(reserve),'total_initial_equity_plus_reserve':str(equity+reserve),'equity_npv_at_common_hypothetical_discount':str(npv),'cashflows':schedule}
def run():
    rows=[cashflow(v,s,b,p) for v in VARIANTS for s in SCENARIOS for b in ('nominal','conservative') for p in PLANS]
    return {'schema':'capitalis155.v1','plans':{p:[str(f),y] for p,(f,y) in PLANS.items()},'assumptions':{'years':LIFE,'discount':str(DISCOUNT),'loan_rate':str(DEBT_RATE),'dscr_threshold':str(DSCR_TARGET),'cashflow_timing':'annual end-of-year; initial capex at t=0','exclusions':'tax, subsidy, fees, inflation, degradation, external income and intra-year liquidity excluded'},'rows':rows,'schedule_count':len(rows),'real_credit_offer':False}
