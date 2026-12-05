"""Fixed offline experiment-design comparison for a passive civil thermal specimen."""
import itertools
import math
import random
from cybernetica.engine import transition
from incertitudo.engine import IncertitudoWorld, T0, AMBIENT
from nidus_ferox.engine import require, sha, branch_name

MODEL='inventio.cooling_discrimination.v1'
HYPOTHESES={'A':(120000,80),'B':(108000,72),'C':(120000,88)}
DESIGNS={'repeat':('late_temperature',)*6,
         'diverse_temperature':('early_temperature','late_temperature')*3,
         'mixed':('late_temperature','late_heat')*3}
# All observations are binary threshold readouts with independent synthetic uniform noise.
SENSORS={'early_temperature':(600,'K',1.0), 'late_temperature':(1800,'K',1.0),
         'late_heat':(1800,'J',200000.0)}


def validate(p):
    require(isinstance(p,dict) and set(p)=={'design','truth','seed'},'invalid parameters')
    require(isinstance(p['design'],str) and p['design'] in DESIGNS,'invalid design')
    require(isinstance(p['truth'],str) and p['truth'] in HYPOTHESES,'invalid synthetic truth')
    require(type(p['seed']) is int and 0<=p['seed']<2**32,'invalid seed')
    return dict(p)


def entropy(p):
    return -math.fsum(v*math.log2(v) for v in p if v>0)


def predictions():
    result={}
    for sensor,(t,unit,noise) in SENSORS.items():
        means={}; balances={}
        for h,(c,g) in HYPOTHESES.items():
            end,heat,res=transition(T0,AMBIENT,0,c,g,t)
            expected=AMBIENT+(T0-AMBIENT)*math.exp(-g*t/c)
            require(abs(end-expected)<1e-10 and abs(heat-c*(T0-end))<1e-7,'thermal crosscheck failed')
            means[h]=end if unit=='K' else heat; balances[h]=res
        threshold=(means['A']+means['C' if unit=='K' else 'B'])/2
        probs={h:max(0.,min(1.,(m+noise-threshold)/(2*noise))) for h,m in means.items()}
        result[sensor]={'time_s':t,'unit':unit,'uniform_halfwidth':noise,'threshold':threshold,
                        'means':means,'p_one':probs,'balance_J':balances}
    return result


def likelihood(design,bits,table):
    return {h:math.prod(table[s]['p_one'][h] if b else 1-table[s]['p_one'][h]
                        for s,b in zip(design,bits)) for h in HYPOTHESES}


def posterior(design,bits,table):
    weights=likelihood(design,bits,table); total=math.fsum(weights.values())
    return (total/len(HYPOTHESES),{h:w/total for h,w in weights.items()}) if total else (0.,None)


def evaluate(design,table):
    outcomes=[]
    for bits in itertools.product((0,1),repeat=len(design)):
        prob,post=posterior(design,bits,table)
        outcomes.append({'bits':list(bits),'probability':prob,'posterior':post})
    total=math.fsum(o['probability'] for o in outcomes)
    require(abs(total-1)<1e-12,'probability mass mismatch')
    prior=math.log2(len(HYPOTHESES)); expected=math.fsum(o['probability']*entropy(o['posterior'].values()) for o in outcomes if o['posterior'] is not None)
    accuracy=math.fsum(o['probability']*max(o['posterior'].values()) for o in outcomes if o['posterior'] is not None)
    return {'outcomes':outcomes,'probability_mass':total,'prior_entropy_bits':prior,
            'expected_posterior_entropy_bits':expected,'expected_information_gain_bits':prior-expected,
            'expected_map_accuracy':accuracy}


def run(parameters):
    p=validate(parameters); table=predictions(); design=DESIGNS[p['design']]; analysis=evaluate(design,table)
    # Same seed gives paired noise quantiles by observation position, not identical instruments.
    rng=random.Random(p['seed']); bits=[]; observations=[]
    for sensor in design:
        u=rng.random(); spec=table[sensor]; value=spec['means'][p['truth']]+(2*u-1)*spec['uniform_halfwidth']; b=int(value>=spec['threshold']); bits.append(b)
        observations.append({'sensor':sensor,'analog_synthetic':value,'binary':b})
    prob,post=posterior(design,bits,table); require(post is not None,'impossible observation')
    # A and B have identical temperature histories: a structural ambiguity, not a numerical failure.
    gaps=[]
    for a,b in itertools.combinations(HYPOTHESES,2):
        if all(abs(table[s]['p_one'][a]-table[s]['p_one'][b])<1e-12 for s in design): gaps.append([a,b])
    residues=[{'kind':'SYNTHETIC_LIKELIHOOD','note':'Finite candidate set, equal prior and fictional sensor noise; not calibrated.'}]
    for pair in gaps: residues.append({'kind':'OBSERVATIONALLY_EQUIVALENT','hypotheses':pair})
    residues.append({'kind':'UNRESOLVED_ALTERNATIVES','posterior':post,'note':'No hypothesis removed; posterior conditional on the specified models and noise.'})
    return {'schema':'inventio.report.v1','model':MODEL,'parameters':p,'physical_validation':False,
            'hypotheses':{h:{'capacity_J_K':c,'conductance_W_K':g} for h,(c,g) in HYPOTHESES.items()},
            'sensors':table,'design':list(design),'observations':observations,'outcomes':analysis.pop('outcomes'),
            'posterior':post,'observation_probability':prob,'residues':residues,
            'metrics':{**analysis,'observations':len(bits),'outcomes_enumerated':2**len(bits),'unique_sensor_types':len(set(design)),
                       'realized_posterior_entropy_bits':entropy(post.values()),'realized_entropy_change_bits':math.log2(len(HYPOTHESES))-entropy(post.values()),
                       'observationally_equivalent_pairs':gaps}}


class InventioWorld(IncertitudoWorld):
    def run_inventio(self,branch,expected,parameters):
        p=validate(parameters); branch=branch_name(branch); slot='inventio:'+sha({'model':MODEL,'parameters':p}); cost=6
        with self.conn() as c:
            c.execute('BEGIN IMMEDIATE'); s=self.state(c,expected)
            require(c.execute('SELECT head FROM branches WHERE name=?',(branch,)).fetchone()==(expected,),'stale branch head')
            if slot in s['entities']:
                rid=s['entities'][slot]; require(self.get(c,rid)==run(p),'report mismatch'); return {'head':expected,'report':rid,'reused':True,'cost_units':0}
            require(s['budget_spent']+cost<=s['budget_total'],'budget exceeded')
            report=run(p); rid=self.put(c,report); s['entities'][slot]=rid
            for item in report['residues']: s['terril'].append(self.put(c,{'schema':'nidus.residue.v1','source':rid,'item':item}))
            s['budget_spent']+=cost; s['parent']=expected; s['tick']+=1
            head=self.commit(c,branch,expected,s)
            return {'head':head,'report':rid,'reused':False,'cost_units':cost}

    def verify_inventio(self):
        result=self.verify_incertitudo(); seen=set()
        with self.conn() as c:
            for (sid,) in c.execute('SELECT id FROM states'):
                s=self.state(c,sid)
                for slot,rid in s['entities'].items():
                    if not slot.startswith('inventio:'): continue
                    r=self.get(c,rid); p=validate(r['parameters'])
                    require(slot=='inventio:'+sha({'model':MODEL,'parameters':p}),'slot mismatch')
                    if rid not in seen: require(r==run(p),'report replay mismatch'); seen.add(rid)
                    for item in r['residues']: require(sha({'schema':'nidus.residue.v1','source':rid,'item':item}) in s['terril'],'residue missing')
        return {**result,'inventio_reports':len(seen),'inventio_replay':'PASS'}
