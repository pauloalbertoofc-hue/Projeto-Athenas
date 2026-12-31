"""E-046: exhaustive countermodel audit in a bounded Boolean universe, never facts."""
from __future__ import annotations

from .guarded_discovery import plan_validation, read_design
from .induction import read_contract, compile_candidates
from .portuguese import _digest
from .provenance import valid_sha

MODES=('envelope_only','complete_envelope','residual_guarded')


def read_policy(policy,pin,design_pin):
    if (not valid_sha(pin) or not isinstance(policy,dict)
            or set(policy)!={'schema','kind','joint_design_sha256','mode'}
            or type(policy['schema']) is not int or policy['schema']!=1
            or policy['kind']!='residual_abstention_policy'
            or policy['joint_design_sha256']!=design_pin or policy['mode'] not in MODES
            or _digest(policy)!=pin):
        raise ValueError('Invalid or unbound residual policy')
    return policy['mode']


def _encode(table,ids):
    return sum((1<<i) for i,p in enumerate(ids) if table.get(p)==1)


def _constraints(table,ids):
    return sum(1<<i for i,p in enumerate(ids) if p in table and table[p] is not None),_encode(table,ids)


def _audit_universe(contract,contract_pin,design,design_pin,discovery_transcript,validation_transcript):
    """Called only with transcripts already replayed by assess; no external outcomes."""
    fs,points,bases=read_contract(contract,contract_pin)
    roles,external=read_design(design,design_pin,contract_pin,points)
    ids=tuple(sorted(points))
    family=compile_candidates(fs,points,bases,{},contract['max_degree'],contract['max_terms'],'structured')
    internal={_encode(c['predictions'],ids) for c in family}
    patterns=[_constraints(t,ids) for t in external.values()]
    d={o['point']:o['observed'] for o in discovery_transcript['observations']}
    v={o['point']:o['observed'] for o in validation_transcript['observations']}
    dm,dy=_constraints(d,ids);vm,vy=_constraints(v,ids)
    dc,vc=design['discovery']['max_errors'],design['validation']['max_errors']
    k=e=u=0;witness=None
    all_ones=(1<<len(ids))-1
    any_one=0;all_one=all_ones
    for word in range(1<<len(ids)):
        if ((word^dy)&dm).bit_count()>dc or ((word^vy)&vm).bit_count()>vc:
            continue
        any_one|=word;all_one&=word
        if word in internal:k+=1
        elif any(((word^y)&m)==0 for m,y in patterns):e+=1
        else:
            u+=1
            if witness is None:witness={p:(word>>i)&1 for i,p in enumerate(ids)}
    total=k+e+u
    consensus={}
    for p in roles['reserved']:
        bit=1<<ids.index(p)
        consensus[p]=1 if total and all_one&bit else 0 if total and not any_one&bit else None
    return {'universe_table_count':1<<len(ids),'compatible_table_count':total,
            'internal_compatible_count':k,'declared_external_compatible_count':e,
            'residual_compatible_count':u,'outside_family_compatible_count':e+u,
            'residual_witness':witness,'residual_witness_sha256':_digest(witness) if witness is not None else None,
            'reserved_consensus_over_boolean_universe':consensus}


def assess(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
           proposal,proposal_pin,transcript,transcript_pin,policy,policy_pin):
    mode=read_policy(policy,policy_pin,design_pin)
    replay=plan_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                           proposal,proposal_pin,transcript,transcript_pin)
    audit=_audit_universe(contract,contract_pin,design,design_pin,discovery_transcript,transcript)
    if audit['internal_compatible_count']!=replay['known_survivor_count']:
        raise ValueError('Internal table count disagrees with committed replay')
    # For an external full table compatible within both phase bounds, its
    # matching declared pattern necessarily survives both phases.
    if audit['declared_external_compatible_count'] and not replay['outside_survivor_count']:
        raise ValueError('Declared envelope disagrees with full-table audit')
    complete=replay['discovery_complete'] and replay['validation_complete']
    terminal=replay['next_observation'] is None
    eligible=terminal and replay['coverage']=='known_only'
    accepts=eligible and (mode!='complete_envelope' or complete) and (
        mode!='residual_guarded' or audit['residual_compatible_count']==0)
    if accepts and mode=='residual_guarded' and audit['outside_family_compatible_count']:
        raise ValueError('Residual-guarded acceptance cannot retain compatible outside tables')
    decision=('await_observation' if not terminal else 'abstain' if not accepts else
              'conditional_membership_supported' if mode=='residual_guarded' else 'baseline_envelope_accept')
    reasons=[]
    if not terminal:reasons.append('validation_observation_pending')
    if replay['coverage']!='known_only':reasons.append('envelope_not_known_only')
    if not complete:reasons.append('observable_partitions_incomplete')
    if audit['residual_compatible_count']:reasons.append('unmodeled_compatible_tables_exist')
    if audit['declared_external_compatible_count']:reasons.append('declared_external_compatible_tables_exist')
    if not audit['compatible_table_count']:reasons.append('no_compatible_boolean_table')
    return {**audit,'scope':'experimental_advisory_residual_abstention_only',
            'contract_sha256':contract_pin,'joint_design_sha256':design_pin,
            'discovery_transcript_sha256':discovery_transcript_pin,'proposal_sha256':proposal_pin,
            'transcript_sha256':transcript_pin,'policy_sha256':policy_pin,'mode':mode,
            'decision':decision,'conditional_membership_accepted_by_rule':accepts,
            'envelope_coverage':replay['coverage'],'envelope_singleton':replay['singleton_under_envelope'],
            'discovery_complete':replay['discovery_complete'],'validation_complete':replay['validation_complete'],
            'validation_status':replay['status'],'next_observation':replay['next_observation'],
            'universe_closed_as_model':True,'outside_coverage_verified':False,
            'reasons':reasons,'unknown_probability_estimated':False,'scientific_acceptance':False,
            'reserved_outcomes_used':False,'observations_acquired':False,'policy_chronology_verified':False,
            'validation_independence_verified':False,'discovery_error_bound_verified':False,
            'validation_error_bound_verified':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
