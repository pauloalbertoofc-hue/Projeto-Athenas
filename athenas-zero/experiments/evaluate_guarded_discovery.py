"""E-045: compare three guards, with independent direct-distance E-044 oracle."""
from itertools import product
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.portuguese import _digest
from evaluate_active_discovery import Oracle,oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'guarded_discovery_v1'
OUT=ROOT/'experiments'/'results'/'guarded_discovery_v1.json'
POLICIES=('wildcard','validation_only','joint')


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def design_for(case,policy):
    c=case['contract']
    costs=case['costs']
    observed=set(costs['discovery'])|set(costs['validation'])
    if policy=='wildcard':
        ext=[{'id':'ext_wild','predictions':dict.fromkeys(sorted(observed),None)}]
    else:
        ext=[{'id':row['id'],'predictions':{p:None if policy=='validation_only' and p in costs['discovery'] else v
                                            for p,v in row['predictions'].items()}} for row in case['outside_patterns']]
    return {'schema':1,'kind':'guarded_discovery_design','contract_sha256':_digest(c),
            **{role:{'strategy':'minimax','budget':8,'max_errors':1,'costs':costs[role]}
               for role in ('discovery','validation')},'outside_patterns':ext}


def check(oracle,r,history):
    oracle.check(r,history,8,'minimax','validation')  # validates external IDs and discrepancies too
    k,e=len(r['known_survivor_ids']),len(r['outside_survivor_ids'])
    assert r['known_survivor_count']==k and r['outside_survivor_count']==e
    assert r['coverage']==('ambiguous' if k and e else 'known_only' if k else 'outside_only' if e else 'inconsistent')
    assert not r['outside_coverage_verified']


def simulate(case,outcomes,family,policy,derr,verr):
    c=case['contract'];cp=_digest(c);d=design_for(case,policy);dp=_digest(d)
    external={row['id']:row['predictions'] for row in d['outside_patterns']}
    dt={'schema':1,'design_sha256':dp,'observations':[]}
    oracle=Oracle(family,external,d['discovery']['costs'],1)
    checks=0
    try:
        while True:
            r=plan(c,cp,d,dp,dt,_digest(dt));check(oracle,r,dt['observations']);checks+=1
            if not r['next_observation']:break
            p=r['next_observation']['point']
            dt['observations'].append({'point':p,'observed':outcomes[p]^int(derr and not dt['observations'])})
        proposal=r['proposal'];pp=r['proposal_sha256']
        assert proposal is not None and _digest(proposal)==pp
        assert [x['id'] for x in proposal['outside_survivors']]==r['outside_survivor_ids']
        assert all(x['discovery_discrepancies']==r['outside_discrepancies'][x['id']] for x in proposal['outside_survivors'])
        assert [x['id'] for x in proposal['candidates']]==r['known_survivor_ids']
    finally:oracle.future.cache_clear()
    vt={'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]}
    admitted={k:external[k] for k in r['outside_survivor_ids']}
    o=Oracle({k:family[k] for k in r['known_survivor_ids']},admitted,d['validation']['costs'],1)
    try:
        while True:
            q=plan_validation(c,cp,d,dp,dt,_digest(dt),proposal,pp,vt,_digest(vt))
            check(o,q,vt['observations']);checks+=1
            assert set(q['outside_survivor_ids'])<=set(admitted)
            if not q['next_observation']:break
            p=q['next_observation']['point']
            vt['observations'].append({'point':p,'observed':outcomes[p]^int(verr and not vt['observations'])})
    finally:o.future.cache_clear()
    assert q['outside_discovery_discrepancies']==r['outside_discrepancies']
    assert q['discovery_spent']==r['spent'] and not q['joint_error_budget_pooled']
    return {'id':case['id'],'policy':policy,'discovery_error':derr,'validation_error':verr,
            'discovery':dt['observations'],'validation':vt['observations'],'checks':checks,
            'd_coverage':r['coverage'],'v_coverage':q['coverage'],
            'd_known':r['known_survivor_ids'],'v_known':q['known_survivor_ids'],
            'd_outside':r['outside_survivor_ids'],'v_outside':q['outside_survivor_ids'],
            'd_spent':r['spent'],'v_spent':q['spent'],'singleton':q['singleton_under_envelope']}


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json')
    rows=[]
    for case in cases:
        family=oracle_family(case['contract'])
        for policy in POLICIES:
            for derr,verr in product((0,1),repeat=2):
                rows.append(simulate(case,outcomes[case['id']],family,policy,derr,verr))
    refs=load(DATA/f'references_{split}.json')  # only after every trajectory
    summary={}
    for row in rows:
        ref=refs[row['id']];row['class']=ref['class']
        truth='h_'+_digest(ref['truth'])
        dknown=row.pop('d_known');vknown=row.pop('v_known')
        row['d_residue']=len(dknown);row['v_residue']=len(vknown)
        row['truth_retained']=truth in vknown
        row['truth_retained_discovery']=truth in dknown
        target='ext_wild' if row['policy']=='wildcard' else ref['declared_id']
        row['declared_retained']=target in row['v_outside'] if ref['class']=='declared' else None
        if ref['class']=='representable':
            assert row['truth_retained'] and row['truth_retained_discovery']
            assert row['v_coverage']!='outside_only'
        if ref['class']=='declared':
            assert row['declared_retained'] and target in row['d_outside']
            assert row['v_coverage']!='known_only'
        if row['policy']=='wildcard':
            assert row['v_outside']==['ext_wild']
        k=f"{row['policy']}_{row['discovery_error']}{row['validation_error']}"
        s=summary.setdefault(k,dict(worlds=0,representable=0,representable_retained=0,declared=0,
                                    declared_retained=0,unmodeled=0,false_known_only_unmodeled=0,
                                    d_residue=0,v_residue=0,d_cost=0,v_cost=0,singletons=0,
                                    d_mixed=0,v_mixed=0,v_known_only=0,v_outside_only=0,v_inconsistent=0,checks=0))
        vals={'worlds':1,'representable':int(ref['class']=='representable'),'representable_retained':int(row['truth_retained']),
              'declared':int(ref['class']=='declared'),'declared_retained':int(row['declared_retained'] is True),
              'unmodeled':int(ref['class']=='unmodeled'),
              'false_known_only_unmodeled':int(ref['class']=='unmodeled' and row['v_coverage']=='known_only'),
              'd_residue':row['d_residue'],'v_residue':row['v_residue'],'d_cost':row['d_spent'],'v_cost':row['v_spent'],
              'singletons':row['singleton'],'d_mixed':row['d_coverage']=='ambiguous','v_mixed':row['v_coverage']=='ambiguous',
              'v_known_only':row['v_coverage']=='known_only','v_outside_only':row['v_coverage']=='outside_only',
              'v_inconsistent':row['v_coverage']=='inconsistent','checks':row['checks']}
        for field,value in vals.items():s[field]+=value
    return {'worlds':len(cases),'trajectories':len(rows),'checks':sum(row['checks'] for row in rows),'summary':summary,'rows':rows}


if __name__=='__main__':
    report={'experiment':'E-045','schema':1,'calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_synthetic_advisory_only','outside_coverage_verified':False,
            'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        r=report[split]
        print(split,r['worlds'],r['trajectories'],r['checks'])
        for p in POLICIES:print(p,r['summary'][p+'_11'])
