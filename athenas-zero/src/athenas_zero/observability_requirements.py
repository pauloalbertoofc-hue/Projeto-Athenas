"""E-050: exact essential-coordinate certificates and minimum fresh observation design."""
from __future__ import annotations

from copy import deepcopy
from itertools import product

from .guarded_discovery import read_design
from .induction import read_contract,compile_candidates
from .portuguese import _digest
from .provenance import valid_sha
from .residual_abstention import _encode


def _read_policy(policy,pin,cp,dp,points,roles,source_costs):
    if (not valid_sha(pin) or not isinstance(policy,dict)
            or set(policy)!={'schema','kind','source_contract_sha256','source_design_sha256',
                             'minimum_reserved_points','point_costs'}
            or type(policy['schema']) is not int or policy['schema']!=1
            or policy['kind']!='observability_requirements_policy'
            or policy['source_contract_sha256']!=cp or policy['source_design_sha256']!=dp
            or type(policy['minimum_reserved_points']) is not int
            or not len(roles['reserved'])<=policy['minimum_reserved_points']<=len(points)-2
            or not isinstance(policy['point_costs'],dict) or set(policy['point_costs'])!=set(points)
            or any(type(v) is not int or not 1<=v<=5 for v in policy['point_costs'].values())
            or any(policy['point_costs'][p]!=v for p,v in source_costs.items())
            or _digest(policy)!=pin):
        raise ValueError('Invalid or unbound E-050 prospective observability policy')


def _key(row):
    return row['total_cost'],tuple(row['discovery_point_ids']),tuple(row['validation_point_ids'])


def _minimum_schedules(essential,free,dc,vc,minimum_reserved,costs,db,vb):
    """Enumerate essential allocations and exactly one filler for each empty phase."""
    k=len(essential)+len(free);best=affordable=None;evaluated=0;within=0
    clean=tuple(i for i,cap in enumerate((dc,vc)) if cap==0)
    if essential and not clean:return best,affordable,evaluated,within
    for positions in product(clean,repeat=len(essential)):
        d=tuple(p for p,i in zip(essential,positions) if i==0)
        v=tuple(p for p,i in zip(essential,positions) if i==1)
        if len(d)>8 or len(v)>8:continue
        d_filler=(None,) if d else free
        v_filler=(None,) if v else free
        for a,b in product(d_filler,v_filler):
            if a is not None and a==b:continue
            dd=tuple(sorted(d+((a,) if a is not None else ())))
            vv=tuple(sorted(v+((b,) if b is not None else ())))
            if not dd or not vv or k-len(dd)-len(vv)<minimum_reserved:continue
            dcst=sum(costs[p] for p in dd);vcst=sum(costs[p] for p in vv)
            row={'discovery_point_ids':list(dd),'validation_point_ids':list(vv),
                 'reserved_point_ids':sorted(set(essential+free)-set(dd)-set(vv)),
                 'discovery_cost':dcst,'validation_cost':vcst,'total_cost':dcst+vcst}
            evaluated+=1
            if best is None or _key(row)<_key(best):best=row
            if dcst<=db and vcst<=vb:
                within+=1
                if affordable is None or _key(row)<_key(affordable):affordable=row
    return best,affordable,evaluated,within


def _derive(contract,design,schedule,costs):
    c=deepcopy(contract);d=deepcopy(design)
    for role in ('discovery','validation','reserved'):
        selected=set(schedule[role+'_point_ids'])
        for point in c['points']:
            if point['id'] in selected:point['role']=role
    cp=_digest(c);d['contract_sha256']=cp
    observe=sorted(schedule['discovery_point_ids']+schedule['validation_point_ids'])
    for role in ('discovery','validation'):
        d[role]['strategy']='fixed'
        d[role]['costs']={p:costs[p] for p in schedule[role+'_point_ids']}
    for row in d['outside_patterns']:
        row['predictions']={p:row['predictions'].get(p) for p in observe}
    dp=_digest(d)
    _,points,_=read_contract(c,cp);read_design(d,dp,cp,points)
    if any(sum(d[role]['costs'].values())>d[role]['budget'] for role in ('discovery','validation')):
        raise ValueError('Derived complete schedule over budget')
    return {'contract':c,'contract_sha256':cp,'design':d,'design_sha256':dp}


def assess(contract,contract_pin,design,design_pin,policy,policy_pin):
    fs,points,bases=read_contract(contract,contract_pin)
    roles,patterns=read_design(design,design_pin,contract_pin,points)
    source_costs={**design['discovery']['costs'],**design['validation']['costs']}
    _read_policy(policy,policy_pin,contract_pin,design_pin,points,roles,source_costs)
    ids=tuple(sorted(points));n=len(ids);costs=policy['point_costs'];min_r=policy['minimum_reserved_points']
    family=compile_candidates(fs,points,bases,{},contract['max_degree'],contract['max_terms'],'structured')
    by_word={_encode(c['predictions'],ids):c for c in family};words=set(by_word)
    def table(w):return {p:(w>>i)&1 for i,p in enumerate(ids)}
    essential=[];free=[];witnesses={}
    for i,p in enumerate(ids):
        bit=1<<i
        candidate=next((w for w in sorted(words) if w^bit not in words),None)
        if candidate is None:free.append(p)
        else:
            essential.append(p)
            witnesses[p]={'internal_candidate_id':by_word[candidate]['id'],
                          'internal_table':table(candidate),'external_table':table(candidate^bit)}
    essential,free=tuple(essential),tuple(free)
    shadow={}
    for name,pattern in sorted(patterns.items()):
        match=next((c for c in family if all(y is None or c['predictions'][p]==y for p,y in pattern.items())),None)
        if match is not None:
            shadow[name]={'internal_candidate_id':match['id'],'internal_table':match['predictions'],
                          'pattern_known_coordinates':{p:y for p,y in pattern.items() if y is not None}}
    dc,vc=design['discovery']['max_errors'],design['validation']['max_errors']
    db,vb=design['discovery']['budget'],design['validation']['budget']
    maximum_reserve=min(n-2,len(free));reserve_possible=min_r<=maximum_reserve
    clean_capacity=8*sum(cap==0 for cap in (dc,vc))
    best=affordable=None;checked=within=0
    if reserve_possible and len(essential)<=clean_capacity:
        best,affordable,checked,within=_minimum_schedules(essential,free,dc,vc,min_r,costs,db,vb)
    template=_derive(contract,design,affordable,costs) if affordable is not None else None
    if affordable is not None and best is None:raise ValueError('Budgeted optimum without theoretical optimum')
    status=('reserve_constraint_impossible' if not reserve_possible else
            'error_or_phase_capacity_impossible' if best is None else
            'additional_budget_required' if affordable is None else
            'class_possible_guard_blocked' if shadow else 'guarded_universal_possible')
    return {'scope':'experimental_advisory_observability_requirements_only','status':status,
            'source_contract_sha256':contract_pin,'source_design_sha256':design_pin,'policy_sha256':policy_pin,
            'universe_table_count':1<<n,'grammar_candidate_count':len(family),
            'essential_point_ids':list(essential),'nonessential_point_ids':list(free),
            'essential_coordinate_witnesses':witnesses,'minimum_logical_observation_count':len(essential),
            'minimum_mandatory_essential_cost':sum(costs[p] for p in essential),
            'source_reserved_point_ids':roles['reserved'],
            'essential_points_in_source_reserve':sorted(set(essential)&set(roles['reserved'])),
            'minimum_reserved_points':min_r,'maximum_structural_reserve_points':maximum_reserve,
            'reserve_constraint_possible':reserve_possible,'clean_phase_capacity':clean_capacity,
            'max_discovery_errors':dc,'max_validation_errors':vc,'discovery_budget':db,'validation_budget':vb,
            'point_costs':deepcopy(costs),'minimal_class_schedules_evaluated':checked,
            'minimal_class_schedules_within_budget':within,
            'minimum_class_schedule_without_budget':best,'minimum_class_schedule_within_budget':affordable,
            'minimum_guarded_schedule_without_budget':best if not shadow else None,
            'minimum_guarded_schedule_within_budget':affordable if not shadow else None,
            'universal_class_discrimination_within_budget':affordable is not None,
            'universal_guarded_discrimination_within_budget':affordable is not None and not shadow,
            'guard_shadow_pattern_ids':list(shadow),'guard_shadow_witnesses':shadow,
            'affordable_class_template_for_fresh_experiment':template,
            'template_guarded_recommendation':template is not None and not shadow,
            'complete_fixed_agenda_required':True,'minimum_one_observation_each_phase':True,
            'reserve_size_not_reduced':True,'source_contract_modified':False,'source_experiment_reopened':False,
            'experiment_activated':False,'operational_policy_changed':False,'scientific_acceptance':False,
            'conditional_membership_accepted_by_rule':False,'observations_acquired':False,
            'discovery_outcomes_used':False,'validation_outcomes_used':False,'reserved_outcomes_used':False,
            'outside_coverage_verified':False,'unknown_probability_estimated':False,
            'policy_chronology_verified':False,'validation_independence_verified':False,
            'error_bounds_verified':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
