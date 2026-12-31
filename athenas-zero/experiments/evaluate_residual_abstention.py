"""E-046: exact finite residual counts and selective risk vs independent completions."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.residual_abstention import assess,MODES
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'residual_abstention_v1'
OUT=ROOT/'experiments'/'results'/'residual_abstention_v1.json'


def load(path):return json.loads(path.read_text(encoding='utf-8'))


@lru_cache(None)
def correction_words(n,degree,terms):
    # Independent inverse ANF enumeration, including all table words.
    N=1<<n;words=[]
    for word in range(1<<N):
        anf=word
        for f in range(n):
            bit=1<<f
            for s in range(N):
                if s&bit and anf&(1<<(s^bit)):anf^=1<<s
        monomials=[s for s in range(N) if anf&(1<<s)]
        if len(monomials)<=terms and all(s.bit_count()<=degree for s in monomials):words.append(word)
    return tuple(words)


def oracle_family(c):
    fs=sorted(c['features']);ids=sorted(p['id'] for p in c['points'])
    index={p['id']:sum(p['values'][f]<<j for j,f in enumerate(fs)) for p in c['points']}
    return {tuple(base['predictions'][p]^((word>>index[p])&1) for p in ids)
            for base in c['bases'] for word in correction_words(len(fs),c['max_degree'],c['max_terms'])}


def oracle(c,d,dh,vh,family):
    ids=sorted(p['id'] for p in c['points'])
    rids=sorted(p['id'] for p in c['points'] if p['role']=='reserved')
    observed={o['point']:o['observed'] for o in dh+vh}
    missing=sorted(set(ids)-set(observed))
    def flips(history,cap):
        ps=[o['point'] for o in history]
        return [subset for k in range(min(len(ps),cap)+1) for subset in combinations(ps,k)]
    dflips=flips(dh,d['discovery']['max_errors']);vflips=flips(vh,d['validation']['max_errors'])
    pattern=[[(p,y) for p,y in row['predictions'].items() if y is not None] for row in d['outside_patterns']]
    k=e=u=0;witness=None;min_word=None;consensus={p:set() for p in rids}
    for df,vf in product(dflips,vflips):
        t=dict(observed)
        for p in df+vf:t[p]^=1
        for values in product((0,1),repeat=len(missing)):
            t.update(zip(missing,values))
            row=tuple(t[p] for p in ids)
            if row in family:k+=1
            elif any(all(t[p]==y for p,y in pat) for pat in pattern):e+=1
            else:
                u+=1;word=sum(bit*(2**i) for i,bit in enumerate(row))
                if min_word is None or word<min_word:min_word=word;witness=dict(t)
            for p in rids:consensus[p].add(t[p])
    return {'universe_table_count':2**len(ids),'compatible_table_count':k+e+u,'internal_compatible_count':k,
            'declared_external_compatible_count':e,'residual_compatible_count':u,'outside_family_compatible_count':e+u,
            'residual_witness':witness,'residual_witness_sha256':_digest(witness) if witness is not None else None,
            'reserved_consensus_over_boolean_universe':{p:next(iter(s)) if len(s)==1 else None for p,s in consensus.items()}}


def simulate(case,outcomes,family,derr,verr):
    c=case['contract'];cp=_digest(c);d={**case['design_fields'],'contract_sha256':cp};dp=_digest(d)
    # Policies committed before transcript generation, not tailored after observations.
    policies=[{'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':dp,'mode':mode} for mode in MODES]
    dt={'schema':1,'design_sha256':dp,'observations':[]}
    while True:
        r=plan(c,cp,d,dp,dt,_digest(dt))
        if not r['next_observation']:break
        p=r['next_observation']['point'];dt['observations'].append({'point':p,'observed':outcomes[p]^int(derr and not dt['observations'])})
    prop=r['proposal'];pp=r['proposal_sha256'];vt={'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]}
    while True:
        q=plan_validation(c,cp,d,dp,dt,_digest(dt),prop,pp,vt,_digest(vt))
        if not q['next_observation']:break
        p=q['next_observation']['point'];vt['observations'].append({'point':p,'observed':outcomes[p]^int(verr and not vt['observations'])})
    assert r['spent']<=d['discovery']['budget'] and q['spent']<=d['validation']['budget']
    expected=oracle(c,d,dt['observations'],vt['observations'],family)
    decisions={}
    for policy in policies:
        z=assess(c,cp,d,dp,dt,_digest(dt),prop,pp,vt,_digest(vt),policy,_digest(policy))
        assert {key:z[key] for key in expected}==expected
        mode=policy['mode'];accept=q['coverage']=='known_only'
        if mode=='complete_envelope':accept=accept and q['discovery_complete'] and q['validation_complete']
        if mode=='residual_guarded':accept=accept and expected['residual_compatible_count']==0
        assert z['conditional_membership_accepted_by_rule']==accept
        assert z['decision']==('abstain' if not accept else 'conditional_membership_supported' if mode=='residual_guarded' else 'baseline_envelope_accept')
        assert not any(z[f] for f in ('scientific_acceptance','unknown_probability_estimated','outside_coverage_verified',
                                     'observations_acquired','reserved_outcomes_used','hypothesis_truth_verified','new_hypothesis_promoted'))
        decisions[mode]={'accepted':accept,'decision':z['decision']}
    return {'id':case['id'],'size':case['size'],'discovery_error':derr,'validation_error':verr,
            'discovery':dt['observations'],'validation':vt['observations'],'coverage':q['coverage'],
            'complete':q['discovery_complete'] and q['validation_complete'],'decisions':decisions,
            'audit':expected}


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json')
    rows=[]
    for case in cases:
        family=oracle_family(case['contract'])
        for derr,verr in [(0,0)] if case['size']==2 else product((0,1),repeat=2):
            rows.append(simulate(case,outcomes[case['id']],family,derr,verr))
    refs=load(DATA/f'references_{split}.json')
    summaries={mode:{str(size):dict(episodes=0,accepted=0,correct_accepts=0,false_accepts=0,abstained=0,
                                    unmodeled_episodes=0,unmodeled_false_accepts=0,declared_false_accepts=0)
                    for size in ('all',2,3,4)} for mode in MODES}
    for row in rows:
        ref=refs[row['id']];row['class']=ref['class']
        for mode,dec in row['decisions'].items():
            accepted=dec['accepted'];correct=ref['class']=='representable'
            for size in ('all',str(row['size'])):
                s=summaries[mode][size];s['episodes']+=1;s['accepted']+=accepted
                s['correct_accepts']+=accepted and correct;s['false_accepts']+=accepted and not correct
                s['abstained']+=not accepted;s['unmodeled_episodes']+=ref['class']=='unmodeled'
                s['unmodeled_false_accepts']+=accepted and ref['class']=='unmodeled'
                s['declared_false_accepts']+=accepted and ref['class']=='declared'
            if mode=='residual_guarded' and accepted:assert correct
    for m in summaries.values():
        for s in m.values():
            s['selective_risk']=s['false_accepts']/s['accepted'] if s['accepted'] else None
            s['coverage']=s['accepted']/s['episodes']
    return {'worlds':len(cases),'trajectories':len(rows),'assessments':len(rows)*len(MODES),
            'summary':summaries,'rows':rows}


if __name__=='__main__':
    report={'experiment':'E-046','schema':1,'calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_finite_boolean_advisory_only','scientific_acceptance':False,
            'outside_coverage_verified':False,'new_hypothesis_promoted':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        r=report[split];print(split,r['worlds'],r['trajectories'],r['assessments'])
        for mode in MODES:print(mode,r['summary'][mode])
    assert report['test']['summary']['residual_guarded']['all']['accepted']>0
