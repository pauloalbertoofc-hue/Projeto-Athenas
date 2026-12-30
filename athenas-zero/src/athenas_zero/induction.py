"""E-040: generate finite structured hypotheses; validate a pinned proposal later."""
from __future__ import annotations

from itertools import combinations, product
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MODES=('structured','minimum','memorization')
ROLES=('discovery','validation','reserved')


def read_contract(obj,pin):
    keys={'schema','kind','features','max_degree','max_terms','points','bases'}
    if (not valid_sha(pin) or not isinstance(obj,dict) or set(obj)!=keys or obj['kind']!='finite_sparse_correction'
            or type(obj['schema']) is not int or obj['schema']!=1
            or not isinstance(obj['features'],list) or not 2<=len(obj['features'])<=4
            or any(not valid_id(v) for v in obj['features']) or len(set(obj['features']))!=len(obj['features'])
            or type(obj['max_degree']) is not int or not 1<=obj['max_degree']<=2
            or type(obj['max_terms']) is not int or not 0<=obj['max_terms']<=2
            or not isinstance(obj['points'],list) or len(obj['points'])!=2**len(obj['features'])
            or not isinstance(obj['bases'],list) or not 1<=len(obj['bases'])<=4):
        raise ValueError('Invalid induction contract')
    fs=tuple(sorted(obj['features']));points={};vectors=set()
    for p in obj['points']:
        if (not isinstance(p,dict) or set(p)!={'id','values','role'} or not valid_id(p['id']) or p['id'] in points
                or p['role'] not in ROLES or not isinstance(p['values'],dict) or set(p['values'])!=set(fs)
                or any(type(y) is not int or y not in (0,1) for y in p['values'].values())):
            raise ValueError('Invalid induction point')
        vector=tuple(p['values'][f] for f in fs)
        if vector in vectors:raise ValueError('Repeated feature vector')
        vectors.add(vector);points[p['id']]=p
    if {p['role'] for p in points.values()}!=set(ROLES):raise ValueError('Each partition must be nonempty')
    bases={}
    for b in obj['bases']:
        if (not isinstance(b,dict) or set(b)!={'id','predictions'} or not valid_id(b['id']) or b['id'] in bases
                or not isinstance(b['predictions'],dict) or set(b['predictions'])!=set(points)
                or any(type(y) is not int or y not in (0,1) for y in b['predictions'].values())):
            raise ValueError('Invalid induction base')
        bases[b['id']]=b['predictions']
    if _digest(obj)!=pin:raise ValueError('Induction contract pin mismatch')
    return fs,points,bases


def read_observations(obj,pin,contract_pin,points,role,proposal_pin=None,complete=False):
    keys={'schema','contract_sha256','observations'}
    if proposal_pin is not None:keys.add('proposal_sha256')
    if (not valid_sha(pin) or not isinstance(obj,dict) or set(obj)!=keys or type(obj['schema']) is not int or obj['schema']!=1
            or obj['contract_sha256']!=contract_pin or (proposal_pin is not None and obj['proposal_sha256']!=proposal_pin)
            or not isinstance(obj['observations'],list) or len(obj['observations'])>len(points)):
        raise ValueError('Invalid or unbound induction observations')
    if _digest(obj)!=pin:raise ValueError('Induction observations pin mismatch')
    obs={}
    allowed={p for p,v in points.items() if v['role']==role}
    for o in obj['observations']:
        if (not isinstance(o,dict) or set(o)!={'point','observed'} or not valid_id(o['point']) or o['point'] not in allowed
                or o['point'] in obs or type(o['observed']) is not int or o['observed'] not in (0,1)):
            raise ValueError('Invalid, repeated or cross-partition observation')
        obs[o['point']]=o['observed']
    if complete and set(obs)!=allowed:raise ValueError('Discovery observations incomplete')
    return obs,allowed


def candidate_id(predictions):
    return 'h_'+_digest(predictions)


def compile_candidates(fs,points,bases,discovery,max_degree,max_terms,mode):
    ids=tuple(sorted(points))
    by_table={}
    def add(table,rep):
        if any(table[p]!=y for p,y in discovery.items()):return
        key=tuple(table[p] for p in ids)
        by_table.setdefault(key,[]).append(rep)
    if mode=='memorization':
        for base,table in sorted(bases.items()):
            flips=sorted(p for p,y in discovery.items() if table[p]!=y)
            add({p:discovery.get(p,table[p]) for p in ids},{'base':base,'patched_discovery_points':flips})
    else:
        terms=[t for d in range(max_degree+1) for t in combinations(fs,d)]
        # The empty monomial is constant 1, not an empty polynomial.
        term_values={t:tuple(int(all(points[p]['values'][f] for f in t)) for p in ids) for t in terms}
        for base,base_table in sorted(bases.items()):
            for k in range(max_terms+1):
                for correction in combinations(terms,k):
                    table={p:base_table[p] ^ (sum(term_values[t][i] for t in correction)%2) for i,p in enumerate(ids)}
                    add(table,{'base':base,'terms':[list(t) for t in correction]})
        if mode=='minimum' and by_table:
            m=min(len(r['terms']) for reps in by_table.values() for r in reps)
            by_table={k:v for k,v in by_table.items() if any(len(r['terms'])==m for r in v)}
    candidates=[]
    for values,reps in by_table.items():
        predictions=dict(zip(ids,values))
        candidates.append({'id':candidate_id(predictions),'predictions':predictions,
            'known_base_ids':sorted(k for k,v in bases.items() if v==predictions),'representations':reps})
    return sorted(candidates,key=lambda c:c['id'])


def propose(contract,contract_pin,discovery,discovery_pin,mode='structured'):
    if mode not in MODES:raise ValueError('Invalid proposal mode')
    fs,points,bases=read_contract(contract,contract_pin)
    obs,_=read_observations(discovery,discovery_pin,contract_pin,points,'discovery',complete=True)
    candidates=compile_candidates(fs,points,bases,obs,contract['max_degree'],contract['max_terms'],mode)
    proposal={'schema':1,'kind':'finite_correction_proposal','contract_sha256':contract_pin,'discovery_sha256':discovery_pin,
        'mode':mode,'validation_point_ids':sorted(p for p,v in points.items() if v['role']=='validation'),
        'reserved_point_ids':sorted(p for p,v in points.items() if v['role']=='reserved'),'candidates':candidates}
    return {'scope':'experimental_advisory_hypothesis_proposal_only','status':'proposal_ready' if candidates else 'no_candidate_after_discovery',
        'proposal':proposal,'proposal_sha256':_digest(proposal),
        'discovery_count':len(obs),'candidate_count':len(candidates),'novel_candidate_count':sum(not c['known_base_ids'] for c in candidates),
        'base_discrepancies':{k:sum(v[p]!=y for p,y in obs.items()) for k,v in sorted(bases.items())},
        'validation_outcomes_used':False,'reserved_outcomes_used':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}


def validate(contract,contract_pin,discovery,discovery_pin,proposal,proposal_pin,validation,validation_pin):
    _,points,_=read_contract(contract,contract_pin)
    if not valid_sha(proposal_pin) or not isinstance(proposal,dict) or _digest(proposal)!=proposal_pin:
        raise ValueError('Invalid proposal pin')
    # Regenerate the entire deterministic proposal from discovery only, not a
    # user-selected subset. A fresh pin alone cannot authorize cherry-picking.
    rebuilt=propose(contract,contract_pin,discovery,discovery_pin,proposal.get('mode'))
    if proposal!=rebuilt['proposal'] or proposal_pin!=rebuilt['proposal_sha256']:
        raise ValueError('Proposal does not reproduce from discovery')
    obs,allowed=read_observations(validation,validation_pin,contract_pin,points,'validation',proposal_pin=proposal_pin)
    candidates=proposal['candidates']
    survivors=[c for c in candidates if all(c['predictions'][p]==y for p,y in obs.items())]
    complete=set(obs)==allowed
    if not candidates:status='no_candidate_after_discovery'
    elif not survivors:status='all_candidates_refuted'
    elif not complete:status='validation_pending'
    elif len(survivors)==1:status='unique_supported_under_family'
    else:status='ambiguous_after_validation'
    consensus={}
    for p in proposal['reserved_point_ids']:
        values={c['predictions'][p] for c in survivors}
        consensus[p]=next(iter(values)) if len(values)==1 else None
    return {'scope':'experimental_advisory_hypothesis_validation_only','status':status,'mode':proposal['mode'],
        'contract_sha256':contract_pin,'discovery_sha256':discovery_pin,'proposal_sha256':proposal_pin,'validation_sha256':validation_pin,
        'candidate_count':len(candidates),'survivor_ids':[c['id'] for c in survivors],
        'survivor_count':len(survivors),'refuted_ids':[c['id'] for c in candidates if c not in survivors],
        'validation_complete':complete,'validation_observation_count':len(obs),'pending_validation_point_ids':sorted(allowed-set(obs)),
        'unique_supported_conditionally':status=='unique_supported_under_family',
        'novel_unique_supported_conditionally':status=='unique_supported_under_family' and not survivors[0]['known_base_ids'],
        'reserved_consensus_predictions':consensus,'reserved_outcomes_used':False,'observations_acquired':False,
        'validation_independence_verified':False,'family_complete_verified':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
