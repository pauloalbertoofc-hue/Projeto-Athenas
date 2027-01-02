"""E-057: prospective provenance discrimination over alternative audit exposures."""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from itertools import combinations
from .portuguese import _digest
from .provenance import valid_id, valid_sha
from .reference_audit import _sealed, _prepare as reference_prepare, assess as reference_assess, VALID
from .shared_bias_controls import PHASES, NULL

NOMINAL = 'nominal'
MODES = ('nominal_only', 'open_topologies', 'ordinary_fixed', 'discriminant_optimal')
GUARDS = ('independence_verified', 'control_truth_verified', 'provenance_truth_verified',
          'error_bounds_verified', 'model_complete_verified', 'source_fault_attributed',
          'stable_target_verified', 'policy_chronology_verified', 'reserved_outcomes_used',
          'observations_acquired', 'prior_membership_decision_changed', 'scientific_acceptance',
          'new_hypothesis_promoted')


def _masks(probes, topologies, lanes):
    ids=tuple(sorted(probes)); lane_masks=tuple(sum(1<<i for i,t in enumerate(ids)
        if (probes[t]['phase'],probes[t]['mechanism'])==lane) for lane in lanes)
    pairs=[]
    for a,b in combinations(sorted(topologies),2):
        diff=sum(1<<i for i,t in enumerate(ids)
                 if topologies[a]['probe_predictions'][t]!=topologies[b]['probe_predictions'][t])
        pairs.append((a,b,tuple(diff&m for m in lane_masks)))
    return ids,pairs


def _separated(mask,diffs,caps):
    return any((mask&m).bit_count()>2*k for m,k in zip(diffs,caps))


@lru_cache(maxsize=64)
def _select(costs,budget,caps,signatures):
    """Exact prospective subset optimization; no observed responses enter."""
    best=None;choice=0;cost_by_mask=[0]*(1<<len(costs))
    for mask in range(1<<len(costs)):
        if mask:
            bit=mask&-mask;cost_by_mask[mask]=cost_by_mask[mask^bit]+costs[bit.bit_length()-1]
        cost=cost_by_mask[mask]
        if cost>budget:continue
        sep=[(nominal,_separated(mask,diffs,caps)) for nominal,diffs in signatures]
        key=(-sum(n and s for n,s in sep),-sum(s for _,s in sep),cost,
             tuple(i for i in range(len(costs)) if mask&(1<<i)))
        if best is None or key<best:best=key;choice=mask
    return choice


def _pair_diagnostics(mask,ids,pairs,lanes,caps,probes,topologies):
    selected=[p for i,p in enumerate(ids) if mask&(1<<i)]
    rows=[]
    for a,b,diffs in pairs:
        distances=[(mask&m).bit_count() for m in diffs]
        sep=any(d>2*k for d,k in zip(distances,caps)); witness=None
        if not sep:
            left=topologies[a]['probe_predictions'];right=topologies[b]['probe_predictions']
            witness={p:left[p] for p in selected}
            for lane,cap in zip(lanes,caps):
                changed=[p for p in selected if (probes[p]['phase'],probes[p]['mechanism'])==lane and left[p]!=right[p]]
                for p in changed[:cap]:witness[p]=right[p]
        rows.append({'left':a,'right':b,'separated_under_caps':sep,
                     'lane_distances':[{'phase':p,'mechanism':m,'distance':d,'cap':k}
                                       for (p,m),d,k in zip(lanes,distances,caps)],
                     'overlap_response_witness':witness})
    return rows


def _prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    _sealed(design,design_pin,{'schema','kind','contract_sha256','reference_design','topologies','probe_mechanisms','probes','probe_budget'},
            'dependency_audit_design')
    if design['contract_sha256']!=contract_pin:raise ValueError('E-057 contract mismatch')
    rd=design['reference_design'];rp={'schema':1,'kind':'reference_audit_policy','design_sha256':_digest(rd),'mode':'diverse'}
    base,points,sources,controls,biases,refs,mechanisms,checks,reserved=reference_prepare(
        contract,contract_pin,rd,_digest(rd),rp,_digest(rp))
    diverse={k:r for k,r in checks.items() if r['role']=='diverse'}
    if not isinstance(design['probe_mechanisms'],list) or not 1<=len(design['probe_mechanisms'])<=4:
        raise ValueError('Invalid E-057 probe mechanisms')
    groups={}
    for g in design['probe_mechanisms']:
        if (not isinstance(g,dict) or set(g)!={'id','max_errors'} or not valid_id(g['id'])
                or g['id'] in groups or g['id'] in sources or g['id'] in mechanisms
                or not isinstance(g['max_errors'],dict) or set(g['max_errors'])!=set(PHASES)
                or any(type(k) is not int or not 0<=k<=2 for k in g['max_errors'].values())):
            raise ValueError('Invalid E-057 probe cap')
        groups[g['id']]=g
    if not isinstance(design['probes'],list) or not 2<=len(design['probes'])<=14:
        raise ValueError('Invalid E-057 probes')
    probes={};point_ids={p['id'] for p in contract['points']}
    for p in design['probes']:
        if (not isinstance(p,dict) or set(p)!={'id','mechanism','phase','role','cost'} or not valid_id(p['id'])
                or p['id'] in probes or p['id'] in controls or p['id'] in checks or p['id'] in point_ids
                or not valid_id(p['mechanism']) or p['mechanism'] not in groups or p['phase'] not in PHASES
                or p['role'] not in ('ordinary','discriminant') or type(p['cost']) is not int or not 1<=p['cost']<=5):
            raise ValueError('Invalid E-057 provenance probe')
        probes[p['id']]=p
    if ({p['role'] for p in probes.values()}!={'ordinary','discriminant'}
            or type(design['probe_budget']) is not int or not 0<=design['probe_budget']<=70
            or sum(p['cost'] for p in probes.values() if p['role']=='ordinary')>design['probe_budget']):
        raise ValueError('E-057 ordinary policy not affordable')
    if not isinstance(design['topologies'],list) or not 2<=len(design['topologies'])<=8:
        raise ValueError('Invalid E-057 topology catalog')
    tops={};definitions=set()
    for t in design['topologies']:
        if (not isinstance(t,dict) or set(t)!={'id','verification_additions','probe_predictions'}
                or not valid_id(t['id']) or t['id'] in tops
                or not isinstance(t['verification_additions'],dict)
                or (t['id']==NOMINAL)!=(not t['verification_additions'])
                or not isinstance(t['probe_predictions'],dict) or set(t['probe_predictions'])!=set(probes)
                or any(type(y) is not int or y not in (0,1) for y in t['probe_predictions'].values())):
            raise ValueError('Invalid E-057 topology')
        for a,bs in t['verification_additions'].items():
            if (a not in diverse or not isinstance(bs,list) or not bs
                    or any(not valid_id(b) or b not in biases or b==NULL or b in diverse[a]['bias_profiles'] for b in bs)
                    or bs!=sorted(set(bs))):
                raise ValueError('Invalid E-057 verification exposure addition')
        key=(tuple((a,tuple(bs)) for a,bs in sorted(t['verification_additions'].items())),
             tuple(sorted(t['probe_predictions'].items())))
        if key in definitions:raise ValueError('Duplicate E-057 topology definition')
        definitions.add(key);tops[t['id']]=t
    if NOMINAL not in tops:raise ValueError('Missing E-057 nominal comparator')
    _sealed(policy,policy_pin,{'schema','kind','design_sha256','mode'},'dependency_audit_policy')
    if policy['design_sha256']!=design_pin or policy['mode'] not in MODES:
        raise ValueError('Invalid E-057 policy')
    lanes=tuple((p,m) for p in PHASES for m in sorted(groups));caps=tuple(groups[m]['max_errors'][p] for p,m in lanes)
    ids,pairs=_masks(probes,tops,lanes);mode=policy['mode']
    if mode=='ordinary_fixed':mask=sum(1<<i for i,p in enumerate(ids) if probes[p]['role']=='ordinary')
    elif mode=='discriminant_optimal':
        mask=_select(tuple(probes[p]['cost'] for p in ids),design['probe_budget'],caps,
                     tuple((NOMINAL in (a,b),diff) for a,b,diff in pairs))
    else:mask=0
    selected=[p for i,p in enumerate(ids) if mask&(1<<i)]
    diagnostics=_pair_diagnostics(mask,ids,pairs,lanes,caps,probes,tops)
    schedule=[]
    for phase in PHASES:
        for row in base['binding']['schedule']:
            if row['phase']==phase:schedule.append({**row,'id':f'm{len(schedule):03d}'})
        for p in selected:
            r=probes[p]
            if r['phase']==phase:schedule.append({'id':f'm{len(schedule):03d}','phase':phase,
                'source':r['mechanism'],'kind':'provenance','target':p,'cost':r['cost']})
    binding={'schema':1,'kind':'dependency_audit_binding','contract_sha256':contract_pin,'design_sha256':design_pin,
             'policy_sha256':policy_pin,'reference_binding_sha256':base['binding_sha256'],'schedule':schedule,
             'selected_probe_ids':selected}
    plan={'scope':'experimental_advisory_dependency_audit_only','binding':binding,'binding_sha256':_digest(binding),
          'mode':mode,'selected_probe_ids':selected,'probe_cost':sum(probes[p]['cost'] for p in selected),
          'total_cost':sum(e['cost'] for e in schedule),'assumed_topology_ids':[NOMINAL] if mode=='nominal_only' else sorted(tops),
          'pair_diagnostics':diagnostics,'nominal_separated_count':sum(r['separated_under_caps'] and NOMINAL in (r['left'],r['right']) for r in diagnostics),
          'separated_pair_count':sum(r['separated_under_caps'] for r in diagnostics),
          'nominal_not_separable_even_with_all_probes':sorted(b if a==NOMINAL else a for a,b,diff in pairs
              if NOMINAL in (a,b) and not _separated((1<<len(ids))-1,diff,caps)),**dict.fromkeys(GUARDS,False)}
    return plan,base,points,tops,probes,dict(zip(lanes,caps))


def prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    return _prepare(contract,contract_pin,design,design_pin,policy,policy_pin)[0]


def _reference_variant(rd,topology):
    # E-056 itself is unmodified; construct a fresh, pinned counterfactual design.
    variant=deepcopy(rd)
    for a in variant['checks']:
        a['bias_profiles']=sorted(set(a['bias_profiles'])|set(topology['verification_additions'].get(a['id'],())))
    pin=_digest(variant)
    policy={'schema':1,'kind':'reference_audit_policy','design_sha256':pin,'mode':'diverse'}
    return variant,pin,policy,_digest(policy)


def assess(contract,contract_pin,design,design_pin,policy,policy_pin,transcript,transcript_pin):
    plan,base,points,tops,probes,caps=_prepare(contract,contract_pin,design,design_pin,policy,policy_pin)
    schedule=plan['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','binding_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1
            or transcript['binding_sha256']!=plan['binding_sha256']
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(schedule)
            or _digest(transcript)!=transcript_pin):
        raise ValueError('Invalid or unbound E-057 transcript')
    observations=[];probe_obs={lane:[] for lane in caps};spent=0
    for o,e in zip(transcript['observations'],schedule):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=e['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):
            raise ValueError('E-057 observations must be exact committed prefix')
        spent+=e['cost']
        if e['kind']=='provenance':probe_obs[e['phase'],e['source']].append((e['target'],o['observed']))
        else:
            row=base['binding']['schedule'][len(observations)]
            observations.append({'measurement_id':row['id'],'observed':o['observed']})
    top_rows=[];triples=[];consensus={p:set() for p in points}
    for tid in plan['assumed_topology_ids']:
        top=tops[tid]; lanes=[{'phase':p,'mechanism':m,'cap':k,
            'discrepancies':sum(y!=top['probe_predictions'][t] for t,y in probe_obs[p,m])} for (p,m),k in caps.items()]
        probe_ok=all(r['discrepancies']<=r['cap'] for r in lanes);probe_exact=not any(r['discrepancies'] for r in lanes)
        compatible=[];values=None
        if probe_ok:
            rd,rpin,rp,ppin=_reference_variant(design['reference_design'],top)
            variant_plan=reference_prepare(contract,contract_pin,rd,rpin,rp,ppin)[0]
            # The variant changes exposure but must never change what is measured.
            if variant_plan['binding']['schedule']!=base['binding']['schedule']:
                raise ValueError('Unexpected E-057 counterfactual schedule change')
            bt={'schema':1,'binding_sha256':variant_plan['binding_sha256'],'observations':observations}
            audit=reference_assess(contract,contract_pin,rd,rpin,rp,ppin,bt,_digest(bt))
            compatible=[{**row,'zero_local_errors_possible':row['zero_local_errors_possible'] and probe_exact}
                        for row in audit['pairs'] if row['compatible']]
            if compatible:
                values=audit['conditional_observable_consensus']
                for p,y in values.items():consensus[p].update((0,1) if y is None else (y,))
                triples.extend((tid,row) for row in compatible)
        top_rows.append({'topology_id':tid,'probe_compatible':probe_ok,'probe_lanes':lanes,
                         'compatible_pairs':compatible,'conditional_observable_consensus':values})
    top_ids=sorted({t for t,_ in triples});cats=sorted({r['category'] for _,r in triples})
    complete=len(transcript['observations'])==len(schedule); valid=complete and bool(triples)
    conclusion={'conditional_hidden_dependency_required':valid and NOMINAL not in top_ids,
                'conditional_unique_topology':top_ids[0] if valid and len(top_ids)==1 else None,
                'conditional_unique_category':cats[0] if valid and len(cats)==1 else None,
                'conditional_bias_required':valid and all(r['bias_id']!=NULL for _,r in triples),
                'conditional_reference_corruption_required':valid and all(r['reference_id']!=VALID for _,r in triples),
                'conditional_local_measurement_error_required':valid and not any(r['zero_local_errors_possible'] for _,r in triples),
                'conditional_unique_triple':[triples[0][0],triples[0][1]['bias_id'],triples[0][1]['reference_id']]
                if valid and len(triples)==1 else None}
    pins={'contract_sha256':contract_pin,'design_sha256':design_pin,'policy_sha256':policy_pin,
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':transcript_pin}
    return {'scope':'experimental_advisory_dependency_audit_only',**pins,'plan':plan,'complete':complete,
            'status':('await_measurements' if not complete else 'no_declared_triple_compatible' if not triples
                      else 'topology_identified_conditionally' if len(top_ids)==1 else 'topology_ambiguous'),
            'next_observation':None if complete else deepcopy(schedule[len(transcript['observations'])]),
            'spent':spent,'observation_count':len(transcript['observations']),
            'topologies':top_rows,'compatible_topology_ids':top_ids,'compatible_categories':cats,**conclusion,
            'conditional_observable_consensus':{p:next(iter(v)) if len(v)==1 else None for p,v in consensus.items()},
            'conditional_audit_sha256':_digest({'schema':1,'kind':'dependency_audit_terminal',**pins,
                'topologies':top_rows,'conclusion':conclusion}) if complete else None,**dict.fromkeys(GUARDS,False)}
