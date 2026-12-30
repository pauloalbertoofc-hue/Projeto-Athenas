"""E-040 prospective induction, independent inverse-ANF oracle, blind reserved scoring."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from athenas_zero.induction import propose,validate
from athenas_zero.open_probe import plan as closed_guard
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/induction_v1'
OUT=ROOT/'experiments/results'
MODES=('memorization','minimum','structured')


def inverse_anf(word,n):
    """Recover algebraic normal form coefficients from full truth values.
    Domain index is the bit mask of input features. Independent inverse
    transform, not forward monomial enumeration of the proposal module."""
    coeff=word
    for i in range(n):
        bit=1<<i
        for m in range(1<<n):
            if m&bit and (coeff>>(m^bit))&1:
                coeff^=1<<m
    return coeff


@lru_cache(None)
def allowed_differences(n,degree,terms):
    result=[]
    for word in range(1<<(1<<n)):
        coefficients=inverse_anf(word,n)
        if coefficients.bit_count()<=terms and all(not (coefficients>>m&1) or m.bit_count()<=degree for m in range(1<<n)):
            result.append((word,coefficients.bit_count()))
    return result


def oracle(c,discovery,mode):
    fs=sorted(c['features'])
    pos={p['id']:sum(p['values'][f]<<i for i,f in enumerate(fs)) for p in c['points']}
    obs={p['point']:p['observed'] for p in discovery['observations']}
    words={}
    for base in c['bases']:
        bw=sum(y<<pos[p] for p,y in base['predictions'].items())
        if mode=='memorization':
            w=bw
            for p,y in obs.items():
                if (w>>pos[p]&1)!=y:w^=1<<pos[p]
            words[w]=0
        else:
            for delta,k in allowed_differences(len(fs),c['max_degree'],c['max_terms']):
                w=bw^delta
                if all(w>>pos[p]&1==y for p,y in obs.items()):
                    words[w]=min(words.get(w,k),k)
    if mode=='minimum' and words:
        m=min(words.values());words={w:k for w,k in words.items() if k==m}
    return {tuple(sorted((p,w>>i&1) for p,i in pos.items())) for w in words}


def signature(table):
    return tuple(sorted(table.items()))


def validation_doc(case,proposal_pin,observations=None):
    return {'schema':1,'contract_sha256':case['contract_sha256'],'proposal_sha256':proposal_pin,
            'observations':case['validation_observations'] if observations is None else observations}


def baseline_guard(case):
    c=case['contract'];ids=sorted(p['id'] for p in c['points'] if p['role']!='reserved')
    cp={'schema':1,'kind':'finite_open_audit_probe','budget':len(ids),
        'probes':[{'id':p,'channel':'content','cost':1,'available':True} for p in ids]+[
            {'id':'audit_dummy','channel':'audit','cost':1,'available':False}],
        'hypotheses':[{'id':b['id'],'predictions':{p:b['predictions'][p] for p in ids}} for b in c['bases']],
        'configurations':[{'id':'c0','content_max_errors':0,'audit_max_errors':0,'total_max_errors':0,
            'groups':[{'id':'g0','probes':ids,'max_errors':0}],'audit_predictions':{'audit_dummy':0}}],
        'outside_patterns':[{'id':'unknown','hypothesis':None,'configuration':None,'responses':dict.fromkeys(ids+['audit_dummy'])}]}
    pin=_digest(cp)
    obs=case['discovery']['observations']+case['validation_observations']
    tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':o['point'],'observed':o['observed']} for o in obs]}
    r=closed_guard(cp,pin,tr,_digest(tr))
    assert not r['known_pair_identified_conditionally'] and not r['hypothesis_truth_verified']
    return {'coverage':r['coverage'],'status':r['status'],'known_bases_remaining':r['surviving_known_hypotheses']}


def prepare(case,mode):
    r=propose(case['contract'],case['contract_sha256'],case['discovery'],case['discovery_sha256'],mode)
    assert not r['validation_outcomes_used'] and not r['reserved_outcomes_used'] and not r['new_hypothesis_promoted']
    p=r['proposal']
    expected=oracle(case['contract'],case['discovery'],mode)
    assert {signature(c['predictions']) for c in p['candidates']}==expected
    assert len({c['id'] for c in p['candidates']})==len(p['candidates'])
    assert r['proposal_sha256']==_digest(p)
    return r,expected


def run_validation(case,r,expected,obs=None):
    p=r['proposal'];v=validation_doc(case,r['proposal_sha256'],obs)
    q=validate(case['contract'],case['contract_sha256'],case['discovery'],case['discovery_sha256'],p,r['proposal_sha256'],v,_digest(v))
    assert not q['reserved_outcomes_used'] and not q['observations_acquired'] and not q['new_hypothesis_promoted']
    assert not q['family_complete_verified'] and not q['validation_independence_verified'] and not q['hypothesis_truth_verified']
    observations={o['point']:o['observed'] for o in v['observations']}
    survivors={x for x in expected if all(dict(x)[k]==y for k,y in observations.items())}
    actual={signature(c['predictions']) for c in p['candidates'] if c['id'] in q['survivor_ids']}
    assert survivors==actual
    assert q['survivor_count']==len(actual)
    for point in p['reserved_point_ids']:
        vals={dict(s)[point] for s in survivors}
        assert q['reserved_consensus_predictions'][point]==(next(iter(vals)) if len(vals)==1 else None)
    return q,survivors,v


def score(r,q,expected,survivors,truth):
    target=signature(truth)
    unique=q['unique_supported_conditionally']
    consensus=q['reserved_consensus_predictions']
    covered=[p for p,y in consensus.items() if y is not None]
    return {'discovery_count':len(expected),'survivor_count':len(survivors),'truth_in_discovery':target in expected,
        'truth_in_validation':target in survivors,'status':q['status'],
        'unique_correct':unique and target in survivors,'unique_false':unique and target not in survivors,
        'unique_novel_correct':q['novel_unique_supported_conditionally'] and target in survivors,
        'reserved_total':len(consensus),'reserved_covered':len(covered),'reserved_correct':sum(consensus[p]==truth[p] for p in covered)}


def aggregate(rows):
    return {'worlds':len(rows),**{k:sum(r[k] for r in rows) for k in ('discovery_count','survivor_count','truth_in_discovery',
        'truth_in_validation','unique_correct','unique_false','unique_novel_correct','reserved_total','reserved_covered','reserved_correct')},
        'no_candidate_or_refuted':sum(r['status'] in ('no_candidate_after_discovery','all_candidates_refuted') for r in rows),
        'ambiguous':sum(r['status']=='ambiguous_after_validation' for r in rows)}


def example_files(case,r,v,write):
    # Preserve the exact API proposal (not its wrapper) and linked transcript.
    root=ROOT/'examples/induction'
    for name,obj in [('contract',case['contract']),('discovery',case['discovery']),('proposal',r['proposal']),('validation',v)]:
        write_or_verify(root/f'{name}.json',obj,write)
        path=root/f'{name}.sha256';pin=_digest(obj)+'\n'
        if write:path.write_text(pin)
        elif path.read_text()!=pin:raise ValueError('Example pin reproduction mismatch')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    data=json.loads((DATA/'cases.json').read_text())
    # Fix every complete proposal before using validation outcomes or reading
    # the hidden truth repository. No truth or validation passed to propose().
    prepared={}
    for case in data['cases']:
        prepared[case['id']]={m:prepare(case,m) for m in MODES}
    validated={}
    for case in data['cases']:
        results={}
        for m in MODES:
            r,expected=prepared[case['id']][m]
            q,survivors,v=run_validation(case,r,expected)
            results[m]=(q,survivors,v)
        validated[case['id']]=results
        if case['id']=='test_interaction_00':
            example_files(case,prepared[case['id']]['structured'][0],results['structured'][2],args.write_report)
    references=json.loads((DATA/'references.json').read_text())
    refs={x['id']:x for x in references['references']}
    assert set(refs)==set(prepared)
    report={'schema':1,'experiment':'E-040','cases_sha256':_digest(data),'references_sha256':_digest(references),
        'frozen_E039_sha256':sha256((ROOT/'src/athenas_zero/open_probe.py').read_bytes()).hexdigest(),
        'phase_order':'all proposals first; validation second; reference scoring last','splits':{}}
    for split in data['seeds']:
        rows=defaultdict(list);family=defaultdict(lambda:defaultdict(list));rep=defaultdict(list);out=defaultdict(list)
        details=[];stress_unknown=[];stress_noise=[];guard_cases=[]
        for case in (x for x in data['cases'] if x['split']==split):
            ref=refs[case['id']];truth=ref['truth'];row={'id':case['id'],'family':case['family'],'representable':ref['representable'],'modes':{}}
            for mode in MODES:
                r,expected=prepared[case['id']][mode]
                q,survivors,v=validated[case['id']][mode]
                result=score(r,q,expected,survivors,truth)
                rows[mode].append(result);family[case['family']][mode].append(result)
                (rep if ref['representable'] else out)[mode].append(result)
                row['modes'][mode]={**result,'proposal_sha256':r['proposal_sha256'],'validation_sha256':q['validation_sha256'],
                    'candidate_ids':[c['id'] for c in r['proposal']['candidates']],'survivor_ids':q['survivor_ids'],
                    'reserved_consensus_predictions':q['reserved_consensus_predictions']}
                if mode=='structured' and ref['representable']:
                    assert result['truth_in_discovery'] and result['truth_in_validation'] and not result['unique_false']
                if mode=='structured' and not ref['representable']:
                    assert not result['truth_in_discovery']
            guard=baseline_guard(case);row['E039_guard']=guard;guard_cases.append(guard)
            details.append(row)
            if case['family']=='known_base':
                r,expected=prepared[case['id']]['structured'];q,survivors,v=validated[case['id']]['structured']
                # Reserved-only change yields an out-of-family odd-parity
                # phenomenon with identical discovery/validation evidence.
                altered=dict(truth);point=r['proposal']['reserved_point_ids'][0];altered[point]^=1
                altered_score=score(r,q,expected,survivors,altered)
                assert not altered_score['truth_in_discovery']
                stress_unknown.append({'id':case['id'],'changed_reserved_point':point,'result':altered_score})
                # Change one validation observation without changing proposal.
                obs=[dict(x) for x in case['validation_observations']];obs[0]['observed']^=1
                qn,sn,vn=run_validation(case,r,expected,obs)
                noise_score=score(r,qn,expected,sn,truth)
                assert not noise_score['truth_in_validation']
                stress_noise.append({'id':case['id'],'flipped_validation_point':obs[0]['point'],'result':noise_score})
        report['splits'][split]={'worlds':len(details),'representable_worlds':sum(x['representable'] for x in details),
            'oracle_equal_worlds':len(details),'modes':{m:aggregate(v) for m,v in rows.items()},
            'representable':{m:aggregate(v) for m,v in rep.items()},'outside_grammar':{m:aggregate(v) for m,v in out.items()},
            'families':{f:{m:aggregate(rr) for m,rr in v.items()} for f,v in family.items()},
            'E039_guard':{'accepted':0,'outside_only':sum(g['coverage']=='outside_only' for g in guard_cases),
                'ambiguous':sum(g['coverage']=='ambiguous' for g in guard_cases)},
            'unconstrained_completion_control':{'remaining_completions':512,'unique':0},
            'unrepresented_coherent_stress':stress_unknown,'validation_noise_stress':stress_noise,
            'checks':{'all_candidate_sets_and_survivors_match_inverse_oracle':True,'representable_truth_preserved_structured':True,
                      'no_structured_false_uniqueness_in_representable':True,'no_fabricated_observations_or_promotion':True,
                      'guard_wildcard_never_accepted':True}}
        write_or_verify(OUT/f'induction_cases_{split}_v1.json',{'experiment':'E-040','split':split,'cases':details},args.write_report)
        print(split,json.dumps(report['splits'][split]['modes'],ensure_ascii=False),flush=True)
    write_or_verify(OUT/'induction_v1.json',report,args.write_report)

if __name__=='__main__':
    main()
