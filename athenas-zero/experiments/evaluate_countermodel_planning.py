"""E-047 paired validation policies; projected finite-table oracle independent of masks."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan,plan_validation as envelope_plan
from athenas_zero.countermodel_planning import prepare,plan_validation,MODES
from athenas_zero.portuguese import _digest
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'countermodel_planning_v1'
OUT=ROOT/'experiments'/'results'/'countermodel_planning_v1.json'

def load(path):return json.loads(path.read_text(encoding='utf-8'))


class Oracle:
    """Direct full-table enumeration grouped by validation word; Hamming tree."""
    def __init__(self,c,d,dh,family):
        self.ids=tuple(sorted(d['validation']['costs']));self.costs=tuple(d['validation']['costs'][p] for p in self.ids)
        self.cap=d['validation']['max_errors']
        ids=sorted(p['id'] for p in c['points'])
        patterns={x['id']:x['predictions'] for x in d['outside_patterns']}
        self.admitted={name:{p:t[p] for p in self.ids} for name,t in patterns.items() if
                       sum(t[o['point']] is not None and t[o['point']]!=o['observed'] for o in dh)<=d['discovery']['max_errors']}
        groups={}
        for row in product((0,1),repeat=len(ids)):
            t=dict(zip(ids,row))
            if sum(t[o['point']]!=o['observed'] for o in dh)>d['discovery']['max_errors']:continue
            v=sum(t[p]*(1<<i) for i,p in enumerate(self.ids))
            k,o,r=groups.get(v,(0,0,0))
            if row in family:k+=1
            else:
                o+=1
                if not any(all(y is None or t[p]==y for p,y in pat.items()) for pat in patterns.values()):r+=1
            groups[v]=(k,o,r)
        self.groups=groups
        self.counts=lru_cache(None)(self._counts)
        self.optimum=lru_cache(None)(self._optimum)
        self.worst_counter=lru_cache(None)(self._worst_counter)

    def _counts(self,seen,bits):
        k=o=r=0
        for word,(kk,oo,rr) in self.groups.items():
            if ((word^bits)&seen).bit_count()<=self.cap:k+=kk;o+=oo;r+=rr
        live=[]
        for name,t in self.admitted.items():
            if sum(t[p] is not None and t[p]!=((bits>>j)&1) for j,p in enumerate(self.ids) if seen&(1<<j))<=self.cap:
                live.append(name)
        return k,len(live),o,r,tuple(sorted(live))

    def score(self,seen,bits,mode):
        k,e,o,r,_=self.counts(seen,bits)
        return (int(bool(k and e)),k) if mode=='envelope_minimax' else (o,r,e,k)

    def options(self,seen,bits,balance):
        k,e,*_=self.counts(seen,bits)
        return [i for i,c in enumerate(self.costs) if not seen&(1<<i) and c<=balance] if k or e else []

    def future(self,seen,bits,balance,i,mode):
        return max(self.optimum(seen|1<<i,bits|y<<i,balance-self.costs[i],mode) for y in (0,1))

    def _optimum(self,seen,bits,balance,mode):
        options=self.options(seen,bits,balance)
        return min(self.future(seen,bits,balance,i,mode) for i in options) if options else self.score(seen,bits,mode)

    def choose(self,seen,bits,balance,mode):
        options=self.options(seen,bits,balance)
        return min(options,key=lambda i:(self.future(seen,bits,balance,i,mode),
                                         max(self.score(seen|1<<i,bits|y<<i,mode) for y in (0,1)),
                                         self.costs[i],self.ids[i])) if options else None

    def _worst_counter(self,seen,bits,balance,policy):
        i=self.choose(seen,bits,balance,policy)
        return self.score(seen,bits,'countermodel_minimax') if i is None else max(
            self.worst_counter(seen|1<<i,bits|y<<i,balance-self.costs[i],policy) for y in (0,1))

    def check(self,r,history,budget,mode):
        seen=bits=spent=0
        for ob in history:
            i=self.ids.index(ob['point']);seen|=1<<i;bits|=ob['observed']<<i;spent+=self.costs[i]
        k,e,o,rr,ext=self.counts(seen,bits)
        assert (r['known_survivor_count'],r['outside_survivor_count'],r['outside_family_compatible_count'],
                r['residual_compatible_count'])==(k,e,o,rr)
        assert r['outside_survivor_ids']==list(ext)
        assert r['compatible_table_count']==k+o and r['declared_external_compatible_count']==o-rr
        assert r['spent']==spent<=budget and r['balance']==budget-spent
        assert r['minimax_worst_terminal_score']==list(self.optimum(seen,bits,budget-spent,mode))
        i=self.choose(seen,bits,budget-spent,mode)
        rec=r['next_observation']
        assert (rec['point'] if rec else None)==(self.ids[i] if i is not None else None)
        if i is not None:
            assert rec['cost']==self.costs[i]
            for y,b in enumerate(rec['branches']):
                kk,ee,oo,rrr,_=self.counts(seen|1<<i,bits|y<<i)
                assert b=={'observed':y,'known_remaining':kk,'outside_patterns_remaining':ee,
                           'outside_family_remaining':oo,'residual_remaining':rrr}
        assert r['conditional_membership_accepted_by_rule']==(i is None and k>0 and e==0 and o==0)
        assert r['decision']==('await_observation' if i is not None else
                              'conditional_membership_supported' if k>0 and e==0 and o==0 else 'abstain')
        assert not any(r[f] for f in ('scientific_acceptance','outside_coverage_verified','reserved_outcomes_used',
                                      'observations_acquired','hypothesis_truth_verified','new_hypothesis_promoted'))

    def close(self):
        self.counts.cache_clear();self.optimum.cache_clear();self.worst_counter.cache_clear()


def run_pair(case,outcomes,family,derr,verr):
    c=case['contract'];cp=_digest(c);d={**case['design_fields'],'contract_sha256':cp};dp=_digest(d)
    policies={m:{'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':dp,'mode':m} for m in MODES}
    dt={'schema':1,'design_sha256':dp,'observations':[]}
    while True:
        r=plan(c,cp,d,dp,dt,_digest(dt))
        if not r['next_observation']:break
        p=r['next_observation']['point'];dt['observations'].append({'point':p,'observed':outcomes[p]^int(derr and not dt['observations'])})
    prop=r['proposal'];pp=r['proposal_sha256'];budget=d['validation']['budget']
    oracle=Oracle(c,d,dt['observations'],family)
    assert set(oracle.admitted)=={x['id'] for x in prop['outside_survivors']}
    rows=[]
    try:
        scores={mode:list(oracle.worst_counter(0,0,budget,mode)) for mode in MODES}
        assert scores['countermodel_minimax']<=scores['envelope_minimax']
        for mode,policy in policies.items():
            pin=_digest(policy);b=prepare(c,cp,d,dp,dt,_digest(dt),prop,pp,policy,pin)
            vt={'schema':1,'design_sha256':b['binding_sha256'],'observations':[]}
            checks=0
            while True:
                q=plan_validation(c,cp,d,dp,dt,_digest(dt),prop,pp,policy,pin,vt,_digest(vt))
                oracle.check(q,vt['observations'],budget,mode);checks+=1
                if mode=='envelope_minimax':
                    ev={'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':vt['observations']}
                    old=envelope_plan(c,cp,d,dp,dt,_digest(dt),prop,pp,ev,_digest(ev))
                    assert (old['next_observation'] and old['next_observation']['point'])==(q['next_observation'] and q['next_observation']['point'])
                    for field in ('known_survivor_ids','outside_survivor_ids','coverage','spent','minimax_worst_terminal_score'):
                        assert old[field]==q[field]
                if not q['next_observation']:break
                p=q['next_observation']['point'];vt['observations'].append({'point':p,'observed':outcomes[p]^int(verr and not vt['observations'])})
            rows.append({'id':case['id'],'size':case['size'],'mode':mode,'discovery_error':derr,'validation_error':verr,
                         'discovery':dt['observations'],'validation':vt['observations'],'d_cost':r['spent'],'v_cost':q['spent'],
                         'known':q['known_survivor_count'],'outside_family':q['outside_family_compatible_count'],
                         'residual':q['residual_compatible_count'],'outside_patterns':q['outside_survivor_count'],
                         'coverage':q['coverage'],'accepted':q['conditional_membership_accepted_by_rule'],
                         'worst_counter_score':scores[mode],'checks':checks})
    finally:oracle.close()
    return rows


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json')
    rows=[]
    for case in cases:
        family=oracle_family(case['contract'])
        for derr,verr in [(0,0)] if case['size']==2 else product((0,1),repeat=2):
            rows.extend(run_pair(case,outcomes[case['id']],family,derr,verr))
    refs=load(DATA/f'references_{split}.json')
    summary={mode:{str(s):dict(episodes=0,accepted=0,false_accepted=0,abstained=0,residual=0,outside_family=0,
                                validation_cost=0,worst_outside=0,worst_residual=0,checks=0)
                   for s in ('all',2,3,4)} for mode in MODES}
    pairs={}
    comparison={str(s):{'pairs':0,'worst_better':0,'worst_equal':0,'realized_residual_better':0,
                       'realized_residual_equal':0,'realized_residual_worse':0} for s in ('all',2,3,4)}
    for row in rows:
        ref=refs[row['id']];row['class']=ref['class'];row['false_accepted']=row['accepted'] and ref['class']!='representable'
        assert not row['false_accepted']
        for s in ('all',str(row['size'])):
            x=summary[row['mode']][s]
            for key,val in {'episodes':1,'accepted':row['accepted'],'false_accepted':row['false_accepted'],
                            'abstained':not row['accepted'],'residual':row['residual'],'outside_family':row['outside_family'],
                            'validation_cost':row['v_cost'],'worst_outside':row['worst_counter_score'][0],
                            'worst_residual':row['worst_counter_score'][1],'checks':row['checks']}.items():x[key]+=val
        pairs.setdefault((row['id'],row['discovery_error'],row['validation_error']),{})[row['mode']]=row
    for pair in pairs.values():
        a,b=pair['envelope_minimax'],pair['countermodel_minimax']
        for s in ('all',str(a['size'])):
            x=comparison[s];x['pairs']+=1
            x['worst_better']+=b['worst_counter_score']<a['worst_counter_score']
            x['worst_equal']+=b['worst_counter_score']==a['worst_counter_score']
            x['realized_residual_better']+=b['residual']<a['residual']
            x['realized_residual_equal']+=b['residual']==a['residual']
            x['realized_residual_worse']+=b['residual']>a['residual']
    for m in summary.values():
        for x in m.values():
            x['selective_risk']=x['false_accepted']/x['accepted'] if x['accepted'] else None
            x['coverage']=x['accepted']/x['episodes']
    return {'worlds':len(cases),'pairs':len(pairs),'trajectories':len(rows),'checks':sum(x['checks'] for x in rows),
            'summary':summary,'comparison':comparison,'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-047','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_finite_boolean_advisory_only','scientific_acceptance':False,
            'outside_coverage_verified':False,'new_hypothesis_promoted':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        r=report[split];print(split,r['worlds'],r['pairs'],r['trajectories'],r['checks'])
        print('paired',r['comparison'])
        for m in MODES:print(m,r['summary'][m])
