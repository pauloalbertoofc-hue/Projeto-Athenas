"""E-055: prospective discrimination of declared common-mode bias profiles."""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
from itertools import combinations
from .induction import read_contract
from .portuguese import _digest
from .provenance import valid_id,valid_sha
from .countermodel_planning import _transition

PHASES=('discovery','validation')
MODES=('ordinary_fixed','discriminant_optimal')
NULL='no_bias'


def _read(contract,contract_pin,design,design_pin,policy,policy_pin):
    _,points,_=read_contract(contract,contract_pin)
    observable={p:r['role'] for p,r in points.items() if r['role'] in PHASES}
    if (not valid_sha(design_pin) or not isinstance(design,dict)
            or set(design)!={'schema','kind','contract_sha256','sources','controls','profiles','control_budget'}
            or type(design['schema']) is not int or design['schema']!=1
            or design['kind']!='shared_bias_control_design' or design['contract_sha256']!=contract_pin
            or not isinstance(design['sources'],list) or not 2<=len(design['sources'])<=4
            or not isinstance(design['controls'],list) or not 2<=len(design['controls'])<=16
            or not isinstance(design['profiles'],list) or not 2<=len(design['profiles'])<=8
            or type(design['control_budget']) is not int or not 0<=design['control_budget']<=80
            or _digest(design)!=design_pin):
        raise ValueError('Invalid or unbound E-055 design')
    sources={}
    for s in design['sources']:
        if (not isinstance(s,dict) or set(s)!={'id','max_errors','point_cost'} or not valid_id(s['id'])
                or s['id'] in sources or type(s['point_cost']) is not int or not 1<=s['point_cost']<=5
                or not isinstance(s['max_errors'],dict) or set(s['max_errors'])!=set(PHASES)
                or any(type(c) is not int or not 0<=c<=2 for c in s['max_errors'].values())):
            raise ValueError('Invalid E-055 source/phase caps')
        sources[s['id']]=s
    controls={}
    for c in design['controls']:
        if (not isinstance(c,dict) or set(c)!={'id','source','phase','expected','cost','role'}
                or not valid_id(c['id']) or c['id'] in controls or c['id'] in points
                or not valid_id(c['source']) or c['source'] not in sources or c['phase'] not in PHASES
                or type(c['expected']) is not int or c['expected'] not in (0,1)
                or type(c['cost']) is not int or not 1<=c['cost']<=5
                or c['role'] not in ('ordinary','discriminant')):
            raise ValueError('Invalid E-055 control')
        controls[c['id']]=c
    if ({c['role'] for c in controls.values()}!={'ordinary','discriminant'}
            or sum(c['cost'] for c in controls.values() if c['role']=='ordinary')>design['control_budget']):
        raise ValueError('E-055 ordinary comparison is not affordable')
    profiles={};definitions=set()
    for p in design['profiles']:
        if (not isinstance(p,dict) or set(p)!={'id','point_flips','control_flips'} or not valid_id(p['id']) or p['id'] in profiles
                or not isinstance(p['point_flips'],list) or not isinstance(p['control_flips'],list)
                or any(not valid_id(x) or x not in observable for x in p['point_flips'])
                or any(not valid_id(x) or x not in controls for x in p['control_flips'])
                or p['point_flips']!=sorted(set(p['point_flips'])) or p['control_flips']!=sorted(set(p['control_flips']))
                or (p['id']==NULL and (p['point_flips'] or p['control_flips']))
                or (p['id']!=NULL and not p['point_flips'])):
            raise ValueError('Invalid E-055 shared bias profile')
        key=(tuple(p['point_flips']),tuple(p['control_flips']))
        if key in definitions:raise ValueError('Duplicate E-055 profile definition')
        definitions.add(key);profiles[p['id']]=p
    if NULL not in profiles:raise ValueError('Missing no-bias comparator')
    if (not valid_sha(policy_pin) or not isinstance(policy,dict)
            or set(policy)!={'schema','kind','design_sha256','mode'} or type(policy['schema']) is not int or policy['schema']!=1
            or policy['kind']!='shared_bias_control_policy' or policy['design_sha256']!=design_pin
            or policy['mode'] not in MODES or _digest(policy)!=policy_pin):
        raise ValueError('Invalid or unbound E-055 policy')
    return observable,sources,controls,profiles,len(points)-len(observable)


def _pair_masks(controls,profiles,sources):
    ids=tuple(sorted(controls));names=tuple(sorted(profiles))
    lanes=tuple((phase,s) for phase in PHASES for s in sorted(sources))
    caps=tuple(sources[s]['max_errors'][p] for p,s in lanes)
    lane_masks=tuple(sum(1<<i for i,c in enumerate(ids) if (controls[c]['phase'],controls[c]['source'])==lane) for lane in lanes)
    pairs=[]
    for a,b in combinations(names,2):
        dif=set(profiles[a]['control_flips'])^set(profiles[b]['control_flips'])
        mask=sum(1<<i for i,c in enumerate(ids) if c in dif)
        pairs.append((a,b,tuple(mask&lm for lm in lane_masks)))
    return ids,lanes,caps,tuple(pairs)


def _separation(mask,differences,caps):
    return any((mask&m).bit_count()>2*c for m,c in zip(differences,caps))


@lru_cache(maxsize=64)
def _select(costs,budget,caps,signatures):
    """Exact static optimization over at most 16 candidate control events."""
    n=len(costs);best=None;selected=0;cost_by_mask=[0]*(1<<n)
    for mask in range(1<<n):
        if mask:
            bit=mask&-mask;cost_by_mask[mask]=cost_by_mask[mask^bit]+costs[bit.bit_length()-1]
        cost=cost_by_mask[mask]
        if cost>budget:continue
        null_sep=all_sep=0
        for is_null,diffs in signatures:
            if _separation(mask,diffs,caps):
                all_sep+=1;null_sep+=int(is_null)
        key=(-null_sep,-all_sep,cost,tuple(i for i in range(n) if mask&(1<<i)))
        if best is None or key<best:best=key;selected=mask
    return selected


def _pair_report(mask,ids,lanes,caps,pairs,controls,profiles):
    selected=[c for i,c in enumerate(ids) if mask&(1<<i)]
    rows=[]
    for a,b,diffs in pairs:
        distances=[(mask&m).bit_count() for m in diffs]
        sep=any(d>2*c for d,c in zip(distances,caps))
        # For an overlapping pair construct a response accepted by both models.
        witness=None
        if not sep:
            left={c:controls[c]['expected']^int(c in profiles[a]['control_flips']) for c in selected}
            right={c:controls[c]['expected']^int(c in profiles[b]['control_flips']) for c in selected}
            response=dict(left)
            for lane,cap in zip(lanes,caps):
                changed=[c for c in selected if (controls[c]['phase'],controls[c]['source'])==lane and left[c]!=right[c]]
                for c in changed[:cap]:response[c]=right[c]
            witness={'control_responses':response,'common_point_responses_all_zero':True,
                     'left_observable_truth_one_ids':deepcopy(profiles[a]['point_flips']),
                     'right_observable_truth_one_ids':deepcopy(profiles[b]['point_flips'])}
        rows.append({'left':a,'right':b,'separated_under_caps':sep,'same_selected_control_signature':not any(distances),
                     'lane_distances':[{'phase':p,'source':s,'distance':d,'cap':c} for (p,s),d,c in zip(lanes,distances,caps)],
                     'overlap_response_witness':witness})
    return rows


def _prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    points,sources,controls,profiles,reserved=_read(contract,contract_pin,design,design_pin,policy,policy_pin)
    ids,lanes,caps,pairs=_pair_masks(controls,profiles,sources)
    signatures=tuple((NULL in (a,b),diff) for a,b,diff in pairs)
    ordinary=sum(1<<i for i,c in enumerate(ids) if controls[c]['role']=='ordinary')
    mask=ordinary if policy['mode']=='ordinary_fixed' else _select(tuple(controls[c]['cost'] for c in ids),design['control_budget'],caps,signatures)
    selected=[c for i,c in enumerate(ids) if mask&(1<<i)]
    pair_rows=_pair_report(mask,ids,lanes,caps,pairs,controls,profiles)
    all_mask=(1<<len(ids))-1
    separated=sorted(b if a==NULL else a for a,b,diff in pairs if NULL in (a,b) and _separation(mask,diff,caps))
    impossible=sorted(b if a==NULL else a for a,b,diff in pairs if NULL in (a,b) and not _separation(all_mask,diff,caps))
    schedule=[]
    for phase in PHASES:
        for p in sorted(x for x,r in points.items() if r==phase):
            for s in sorted(sources):
                schedule.append({'id':f'm{len(schedule):03d}','source':s,'phase':phase,'kind':'point','target':p,'cost':sources[s]['point_cost']})
        for c in selected:
            row=controls[c]
            if row['phase']==phase:
                schedule.append({'id':f'm{len(schedule):03d}','source':row['source'],'phase':phase,'kind':'control','target':c,'cost':row['cost']})
    cost=sum(controls[c]['cost'] for c in selected)
    binding={'schema':1,'kind':'shared_bias_control_binding','design_sha256':design_pin,'policy_sha256':policy_pin,
             'contract_sha256':contract_pin,'selected_control_ids':selected,'control_cost':cost,'schedule':schedule}
    prepared={'scope':'experimental_advisory_shared_bias_design_only','binding':binding,'binding_sha256':_digest(binding),
              'mode':policy['mode'],'selected_control_ids':selected,'control_cost':cost,'control_budget':design['control_budget'],
              'point_cost':sum(x['cost'] for x in schedule if x['kind']=='point'),'null_separated_profiles':separated,
              'null_separated_count':len(separated),'non_null_profile_count':len(profiles)-1,
              'separated_profile_pair_count':sum(r['separated_under_caps'] for r in pair_rows),
              'pair_diagnostics':pair_rows,'null_not_separable_even_with_all_controls':impossible,
              'source_independence_verified':False,'control_truth_verified':False,'policy_chronology_verified':False,
              'reserved_outcomes_used':False,'observations_acquired':False,'scientific_acceptance':False,'new_hypothesis_promoted':False}
    return prepared,points,sources,controls,profiles,reserved


def prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    return _prepare(contract,contract_pin,design,design_pin,policy,policy_pin)[0]


def _ones(n,i):
    if n<3:return sum(1<<w for w in range(1<<n) if w&(1<<i))
    length=(1<<n)//8
    if i<3:return int.from_bytes(bytes((0xaa,0xcc,0xf0)[i:i+1])*length,'little')
    block=1<<(i-3)
    return int.from_bytes((b'\0'*block+b'\xff'*block)*(length//(2*block)),'little')


def assess(contract,contract_pin,design,design_pin,policy,policy_pin,transcript,transcript_pin):
    prepared,points,sources,controls,profiles,reserved=_prepare(contract,contract_pin,design,design_pin,policy,policy_pin)
    schedule=prepared['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','binding_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1 or transcript['binding_sha256']!=prepared['binding_sha256']
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(schedule) or _digest(transcript)!=transcript_pin):
        raise ValueError('Invalid or unbound E-055 transcript')
    ids=tuple(sorted(points));n=len(ids);all_mask=(1<<(1<<n))-1
    ones={p:_ones(n,i) for i,p in enumerate(ids)}
    lanes={(phase,s):sources[s]['max_errors'][phase] for phase in PHASES for s in sorted(sources)}
    layers={lane:(all_mask,)+(0,)*cap for lane,cap in lanes.items()}
    controls_observed={lane:[] for lane in lanes};spent=0
    for o,r in zip(transcript['observations'],schedule):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=r['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):
            raise ValueError('E-055 transcript is not the committed schedule prefix')
        lane=r['phase'],r['source'];p=r['target'];y=o['observed'];spent+=r['cost']
        if r['kind']=='point':layers[lane]=_transition(layers[lane],ones[p] if y else all_mask^ones[p])
        else:controls_observed[lane].append((p,y))
    rows=[];possible={p:set() for p in ids}
    for name,profile in sorted(profiles.items()):
        mask=all_mask;details=[]
        flips=set(profile['control_flips']);point_flips=set(profile['point_flips'])
        for lane,cap in lanes.items():
            errors=sum(y!=(controls[p]['expected']^int(p in flips)) for p,y in controls_observed[lane])
            residual=cap-errors
            mask&=sum(layers[lane][:residual+1]) if residual>=0 else 0
            details.append({'phase':lane[0],'source':lane[1],'cap':cap,'control_discrepancies':errors,
                            'remaining_point_cap':residual if residual>=0 else None})
        witness=None
        if mask:
            w=(mask&-mask).bit_length()-1
            witness={p:((w>>i)&1)^int(p in point_flips) for i,p in enumerate(ids)}
            for p in ids:
                if mask&ones[p]:possible[p].add(1^int(p in point_flips))
                if mask&(all_mask^ones[p]):possible[p].add(int(p in point_flips))
        rows.append({'id':name,'compatible':bool(mask),'compatible_observable_assignment_count':mask.bit_count(),
                     'compatible_full_table_count':mask.bit_count()*(1<<reserved),'observable_truth_witness':witness,'lanes':details})
    survivors=[r['id'] for r in rows if r['compatible']]
    null_ok=NULL in survivors;complete=len(transcript['observations'])==len(schedule)
    bias_required=bool(survivors) and not null_ok
    status=('await_measurements' if not complete else 'no_declared_profile_compatible' if not survivors else
            'declared_shared_bias_required_conditionally' if bias_required else
            'only_no_bias_compatible_conditionally' if survivors==[NULL] else 'bias_and_no_bias_both_compatible')
    pins={'contract_sha256':contract_pin,'design_sha256':design_pin,'policy_sha256':policy_pin,
          'binding_sha256':prepared['binding_sha256'],'transcript_sha256':transcript_pin}
    return {'scope':'experimental_advisory_shared_bias_audit_only',**pins,'status':status,'complete':complete,
            'plan':prepared,'next_observation':None if complete else deepcopy(schedule[len(transcript['observations'])]),
            'observation_count':len(transcript['observations']),'spent':spent,
            'compatible_profile_ids':survivors,'profiles':rows,'null_compatible':null_ok,
            'conditional_bias_required':complete and bias_required,'provisional_null_excluded':not null_ok,
            'conditional_unique_profile':survivors[0] if complete and len(survivors)==1 else None,
            'conditional_observable_consensus':{p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()},
            'conditional_bias_requirement_sha256':_digest({'schema':1,'kind':'declared_shared_bias_requirement',**pins,'compatible_profiles':rows})
            if complete and bias_required else None,
            'source_fault_attributed':False,'source_independence_verified':False,'control_truth_verified':False,'bias_model_complete_verified':False,
            'stable_target_verified':False,'error_bounds_verified':False,'policy_chronology_verified':False,
            'reserved_outcomes_used':False,'observations_acquired':False,'prior_membership_decision_changed':False,
            'scientific_acceptance':False,'new_hypothesis_promoted':False}
