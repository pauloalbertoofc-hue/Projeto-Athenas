"""E-044 fixed versus minimax discovery; independent direct-distance oracle."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
from athenas_zero.active_discovery import plan, plan_validation
from athenas_zero.portuguese import _digest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'/'active_discovery_v1'
OUT = ROOT/'experiments'/'results'/'active_discovery_v1.json'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


@lru_cache(None)
def correction_words():
    # Independent enumeration: invert each Boolean truth table by Möbius
    # transform, accepting ANF coefficients only within degree/term bounds.
    words = []
    for word in range(1 << 16):
        anf = word
        for f in range(4):
            # coefficient at S ^= coefficient at S without f
            bit = 1 << f
            for s in range(16):
                if s & bit and anf & (1 << (s ^ bit)):
                    anf ^= 1 << s
        terms = [s for s in range(16) if anf & (1 << s)]
        if len(terms) <= 2 and all(s.bit_count() <= 2 for s in terms):
            words.append(word)
    return tuple(words)


def oracle_family(contract):
    fs = sorted(contract['features'])
    encoded = {p['id']: sum(p['values'][f] << j for j, f in enumerate(fs)) for p in contract['points']}
    tables = {}
    for base in contract['bases']:
        for word in correction_words():
            table = {p: base['predictions'][p] ^ ((word >> v)&1) for p, v in encoded.items()}
            tables['h_'+_digest(table)] = table
    return tables


class Oracle:
    """Direct pairs (ID, remaining errors), never engine masks."""
    def __init__(self, known, external, costs, limit):
        self.tables = {**known, **external}
        self.external = set(external)
        self.costs = costs
        self.full = tuple((name, limit) for name in sorted(self.tables))
        self.future = lru_cache(None)(self._future)

    def transition(self, state, p, y):
        return tuple((name, cap-int(self.tables[name][p] is not None and self.tables[name][p]!=y))
                     for name, cap in state if cap >= int(self.tables[name][p] is not None and self.tables[name][p]!=y))

    def counts(self, state):
        e = sum(name in self.external for name, _ in state)
        return len(state)-e,e

    def score(self, state):
        k,e = self.counts(state)
        return int(bool(k and e)), k

    def options(self, state, remaining, balance):
        return tuple(p for p in remaining if self.costs[p] <= balance) if state else ()

    def branch(self, state, remaining, balance, p, strategy):
        rest = tuple(q for q in remaining if q != p)
        return max(self.future(self.transition(state,p,y),rest,balance-self.costs[p],strategy) for y in (0,1))

    def choose(self,state,remaining,balance,strategy):
        options = self.options(state,remaining,balance)
        if not options:
            return None
        if strategy == 'fixed':
            return min(options,key=lambda p:(self.costs[p],p))
        return min(options,key=lambda p:(self.branch(state,remaining,balance,p,'minimax'),
                                         max(self.score(self.transition(state,p,y)) for y in (0,1)),
                                         self.costs[p],p))

    def _future(self,state,remaining,balance,strategy):
        p = self.choose(state,remaining,balance,strategy)
        return self.score(state) if p is None else self.branch(state,remaining,balance,p,strategy)

    def check(self, result, history, budget, strategy, phase):
        # Re-evaluate discrepancy from raw outcomes, not from engine state.
        seen = {o['point']:o['observed'] for o in history}
        d = {name:sum(table[p] is not None and table[p]!=y for p,y in seen.items())
             for name,table in self.tables.items()}
        state = tuple((name,cap-d[name]) for name,cap in self.full if d[name]<=cap)
        remaining = tuple(sorted(set(self.costs)-set(seen)))
        spent = sum(self.costs[p] for p in seen)
        assert spent == result['spent'] <= budget
        assert result['known_discrepancies'] == {k:v for k,v in d.items() if k not in self.external}
        known = sorted(k for k,_ in state if k not in self.external)
        ids = result['survivor_ids'] if phase=='discovery' else result['known_survivor_ids']
        assert known == ids
        if phase=='validation':
            assert result['outside_discrepancies'] == {k:v for k,v in d.items() if k in self.external}
            assert sorted(k for k,_ in state if k in self.external)==result['outside_survivor_ids']
        p = self.choose(state,remaining,budget-spent,strategy)
        rec = result['next_observation']
        assert (rec and rec['point']) == p
        if p:
            for y,branch in enumerate(rec['branches']):
                k,e = self.counts(self.transition(state,p,y))
                assert branch == {'observed':y,'known_remaining':k,'outside_remaining':e}
        if strategy=='minimax':
            assert result['minimax_worst_terminal_score']==list(self.future(state,remaining,budget-spent,strategy))
        assert not result['reserved_outcomes_used'] and not result['observations_acquired']
        assert not result['new_hypothesis_promoted'] and not result['hypothesis_truth_verified']


def simulate(case, outcomes, family, strategy, derr, verr):
    c=case['contract'];cp=_digest(c)
    d={'schema':1,'kind':'active_discovery_design','contract_sha256':cp,'strategy':strategy,
       'budget':8,'costs':case['discovery_costs'],'max_errors':1}
    dp=_digest(d);dt={'schema':1,'design_sha256':dp,'observations':[]}
    oracle=Oracle(family,{},d['costs'],1)
    checks=0
    try:
        while True:
            r=plan(c,cp,d,dp,dt,_digest(dt))
            oracle.check(r,dt['observations'],8,strategy,'discovery');checks+=1
            if r['next_observation'] is None:break
            p=r['next_observation']['point']
            dt['observations'].append({'point':p,'observed':outcomes[p]^int(derr and not dt['observations'])})
        proposal=r['proposal'];pp=r['proposal_sha256']
        assert proposal is not None
        assert {x['id']:x['discovery_discrepancies'] for x in proposal['candidates']} == {
            x:r['known_discrepancies'][x] for x in r['survivor_ids']}
    finally: oracle.future.cache_clear()
    v={'schema':1,'kind':'robust_validation_design','contract_sha256':cp,'proposal_sha256':pp,
       'strategy':'minimax','budget':8,'costs':case['validation_costs'],'max_errors':1,
       'outside_patterns':case['outside_patterns']}
    vp=_digest(v);vt={'schema':1,'design_sha256':vp,'observations':[]}
    o=Oracle({k:family[k] for k in r['survivor_ids']},{x['id']:x['predictions'] for x in v['outside_patterns']},v['costs'],1)
    try:
        while True:
            q=plan_validation(c,cp,d,dp,dt,_digest(dt),proposal,pp,v,vp,vt,_digest(vt))
            o.check(q,vt['observations'],8,'minimax','validation');checks+=1
            if q['next_observation'] is None:break
            p=q['next_observation']['point']
            vt['observations'].append({'point':p,'observed':outcomes[p]^int(verr and not vt['observations'])})
    finally:o.future.cache_clear()
    assert q['discovery_spent']==r['spent'] and not q['joint_error_budget_pooled']
    return {'discovery_survivor_ids':r['survivor_ids'],'validation_survivor_ids':q['known_survivor_ids'],
            'discovery_spent':r['spent'],'validation_spent':q['spent'],'discovery_count':len(dt['observations']),
            'validation_count':len(vt['observations']),'coverage':q['coverage'],
            'singleton':q['singleton_under_envelope'],'checks':checks,
            'discovery':dt['observations'],'validation':vt['observations']}


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json')
    rows=[];worst=[]
    for case in cases:
        family=oracle_family(case['contract'])
        oracle=Oracle(family,{},case['discovery_costs'],1)
        remaining=tuple(sorted(oracle.costs))
        try:
            f=oracle.future(oracle.full,remaining,8,'fixed')[1]
            m=oracle.future(oracle.full,remaining,8,'minimax')[1]
            assert m<=f
            worst.append({'id':case['id'],'fixed':f,'minimax':m})
        finally:oracle.future.cache_clear()
        for strategy in ('fixed','minimax'):
            for derr,verr in product((0,1),repeat=2):
                row=simulate(case,outcomes[case['id']],family,strategy,derr,verr)
                rows.append({'id':case['id'],'strategy':strategy,'discovery_error':derr,
                             'validation_error':verr,**row})
    # References are deliberately held until every trajectory is fixed.
    refs=load(DATA/f'references_{split}.json')
    summary={}
    for row in rows:
        ref=refs[row['id']];truth='h_'+_digest(ref['truth'])
        row['representable']=ref['representable']
        row['truth_retained_discovery']=truth in row.pop('discovery_survivor_ids')
        row['truth_retained_validation']=truth in row.pop('validation_survivor_ids')
        # Reconstruct counts from histories independently after the audit.
        case=next(c for c in cases if c['id']==row['id'])
        family=oracle_family(case['contract'])
        def fits(table,history):return sum(table[o['point']]!=o['observed'] for o in history)<=1
        d=[t for t in family.values() if fits(t,row['discovery'])]
        row['discovery_residue']=len(d)
        row['validation_residue']=sum(fits(t,row['validation']) for t in d)
        if ref['representable']:assert row['truth_retained_discovery'] and row['truth_retained_validation']
        key=f"{row['strategy']}_{row['discovery_error']}{row['validation_error']}"
        s=summary.setdefault(key,dict(worlds=0,representable=0,retained_discovery=0,retained_validation=0,
                                      discovery_residue=0,validation_residue=0,discovery_spent=0,validation_spent=0,
                                      mixed=0,singletons=0,checks=0))
        for field,value in [('worlds',1),('representable',row['representable']),('retained_discovery',row['truth_retained_discovery']),
                            ('retained_validation',row['truth_retained_validation']),('discovery_residue',row['discovery_residue']),
                            ('validation_residue',row['validation_residue']),('discovery_spent',row['discovery_spent']),
                            ('validation_spent',row['validation_spent']),('mixed',row['coverage']=='ambiguous'),
                            ('singletons',row['singleton']),('checks',row['checks'])]:
            s[field]+=value
    comparison={}
    index={(r['id'],r['strategy'],r['discovery_error'],r['validation_error']):r for r in rows}
    for derr,verr in product((0,1),repeat=2):
        diffs=[index[c['id'],'minimax',derr,verr]['discovery_residue']-index[c['id'],'fixed',derr,verr]['discovery_residue'] for c in cases]
        comparison[f'{derr}{verr}']={'smaller':sum(x<0 for x in diffs),'equal':sum(x==0 for x in diffs),'larger':sum(x>0 for x in diffs)}
    return {'worlds':len(cases),'trajectories':len(rows),'worst_strictly_better':sum(r['minimax']<r['fixed'] for r in worst),
            'worst_fixed_total':sum(r['fixed'] for r in worst),'worst_minimax_total':sum(r['minimax'] for r in worst),
            'worst_by_world':worst,'observed_comparison':comparison,'summary':summary,'rows':rows}


if __name__=='__main__':
    report={'experiment':'E-044','schema':1,'calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_synthetic_advisory_only','outside_coverage_verified':False,
            'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
    assert report['test']['worst_strictly_better']>0
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        r=report[split]
        print(split,{k:v for k,v in r.items() if k not in ('rows','worst_by_world')})
