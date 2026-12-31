"""E-045: one prospectively committed external envelope, two independent phases."""
from __future__ import annotations

from .active_discovery import _replay
from .induction import read_contract, compile_candidates
from .portuguese import _digest
from .provenance import valid_id, valid_sha
from .robust_validation import coverage


def _read_phase(phase, ids):
    if (not isinstance(phase, dict) or set(phase) != {'strategy','budget','costs','max_errors'}
            or phase['strategy'] not in ('fixed','minimax')
            or type(phase['budget']) is not int or not 0 <= phase['budget'] <= 40
            or type(phase['max_errors']) is not int or not 0 <= phase['max_errors'] <= 2
            or not 1 <= len(ids) <= 8 or not isinstance(phase['costs'], dict)
            or set(phase['costs']) != set(ids)
            or any(type(v) is not int or not 1 <= v <= 5 for v in phase['costs'].values())):
        raise ValueError('Invalid guarded phase design')


def read_design(design, pin, contract_pin, points):
    if (not valid_sha(pin) or not isinstance(design, dict)
            or set(design) != {'schema','kind','contract_sha256','discovery','validation','outside_patterns'}
            or type(design['schema']) is not int or design['schema'] != 1
            or design['kind'] != 'guarded_discovery_design'
            or design['contract_sha256'] != contract_pin or not isinstance(design['outside_patterns'],list)
            or not 1 <= len(design['outside_patterns']) <= 8 or _digest(design) != pin):
        raise ValueError('Invalid or unbound guarded discovery design')
    ids = {role: sorted(p for p,v in points.items() if v['role']==role)
           for role in ('discovery','validation','reserved')}
    for role in ('discovery','validation'):
        _read_phase(design[role],ids[role])
    allowed = set(ids['discovery']) | set(ids['validation'])
    external = {}
    for row in design['outside_patterns']:
        if (not isinstance(row,dict) or set(row) != {'id','predictions'} or not valid_id(row['id'])
                or not row['id'].startswith('ext_') or row['id'] in external
                or not isinstance(row['predictions'],dict) or set(row['predictions']) != allowed
                or any(v is not None and (type(v) is not int or v not in (0,1))
                       for v in row['predictions'].values())):
            raise ValueError('Invalid external pattern: use ext_ ID and both observable partitions')
        external[row['id']] = row['predictions']
    return ids, external


def _binding(design, pin, proposal_pin):
    # This derived object is never accepted as a replacement prospective design.
    return {'schema':1,'kind':'guarded_validation_binding','joint_design_sha256':pin,
            'proposal_sha256':proposal_pin,**design['validation']}


def _state(r, terminal_status):
    known, outside, pending = r.pop('known'), r.pop('outside'), r.pop('pending')
    k,e = len(known),len(outside)
    status = ('request_observation' if r['next_observation'] is not None else
              'no_compatible_alternative' if not (k or e) else
              terminal_status if not pending else 'budget_exhausted')
    return known, outside, pending, k, e, status


def plan(contract, contract_pin, design, design_pin, transcript, transcript_pin):
    fs,points,bases = read_contract(contract,contract_pin)
    ids,external = read_design(design,design_pin,contract_pin,points)
    family = compile_candidates(fs,points,bases,{},contract['max_degree'],contract['max_terms'],'structured')
    r = _replay(family,external,design['discovery'],design_pin,transcript,transcript_pin)
    known,outside,pending,k,e,status = _state(r,'discovery_complete')
    proposal = None
    if r['next_observation'] is None:
        proposal = {'schema':1,'kind':'guarded_discovery_proposal','contract_sha256':contract_pin,
                    'joint_design_sha256':design_pin,'discovery_transcript_sha256':transcript_pin,
                    'max_discovery_errors':design['discovery']['max_errors'],
                    'grammar_candidate_count':len(family),'discovery_complete':not pending,
                    'pending_discovery_point_ids':pending,'validation_point_ids':ids['validation'],
                    'reserved_point_ids':ids['reserved'],
                    'candidates':[{**c,'discovery_discrepancies':r['known_discrepancies'][c['id']]} for c in known],
                    'outside_survivors':[{'id':name,'discovery_discrepancies':r['outside_discrepancies'][name]}
                                         for name in outside]}
    pp = _digest(proposal) if proposal is not None else None
    binding = _binding(design,design_pin,pp) if pp is not None else None
    return {**r,'scope':'experimental_advisory_guarded_discovery_only','status':status,'coverage':coverage(k,e),
            'contract_sha256':contract_pin,'joint_design_sha256':design_pin,'transcript_sha256':transcript_pin,
            'max_discovery_errors':design['discovery']['max_errors'],'strategy':design['discovery']['strategy'],
            'grammar_candidate_count':len(family),'outside_pattern_count':len(external),
            'known_survivor_ids':[c['id'] for c in known],'outside_survivor_ids':outside,
            'known_survivor_count':k,'outside_survivor_count':e,
            'pending_discovery_point_ids':pending,'discovery_complete':not pending,
            'proposal':proposal,'proposal_sha256':pp,
            'validation_binding':binding,'validation_binding_sha256':_digest(binding) if binding else None,
            'validation_outcomes_used':False,'reserved_outcomes_used':False,'observations_acquired':False,
            'policy_chronology_verified':False,'discovery_error_bound_verified':False,
            'outside_coverage_verified':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}


def plan_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                    proposal,proposal_pin,transcript,transcript_pin):
    rebuilt = plan(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin)
    if (rebuilt['proposal'] is None or not valid_sha(proposal_pin) or not isinstance(proposal,dict)
            or proposal != rebuilt['proposal'] or _digest(proposal) != proposal_pin
            or proposal_pin != rebuilt['proposal_sha256']):
        raise ValueError('Validation requires complete terminal E-045 proposal and replay')
    _,points,_ = read_contract(contract,contract_pin)
    _,external = read_design(design,design_pin,contract_pin,points)
    # Preserve identities, don't recreate eliminated patterns or pool remaining errors.
    admitted = {x['id']:external[x['id']] for x in proposal['outside_survivors']}
    candidates = proposal['candidates']
    binding = rebuilt['validation_binding']
    binding_pin = rebuilt['validation_binding_sha256']
    r = _replay(candidates,admitted,binding,binding_pin,transcript,transcript_pin)
    known,outside,pending,k,e,status = _state(r,'validation_complete')
    singleton = k == 1 and not e
    consensus = {}
    for p in proposal['reserved_point_ids']:
        values = {c['predictions'][p] for c in known}
        consensus[p] = next(iter(values)) if not outside and len(values)==1 else None
    return {**r,'scope':'experimental_advisory_guarded_discovery_validation_only','status':status,
            'coverage':coverage(k,e),'contract_sha256':contract_pin,'joint_design_sha256':design_pin,
            'discovery_transcript_sha256':discovery_transcript_pin,'proposal_sha256':proposal_pin,
            'validation_binding_sha256':binding_pin,'transcript_sha256':transcript_pin,
            'strategy':design['validation']['strategy'],'max_discovery_errors':proposal['max_discovery_errors'],
            'max_validation_errors':design['validation']['max_errors'],'discovery_complete':proposal['discovery_complete'],
            'discovery_spent':rebuilt['spent'],'discovery_balance':rebuilt['balance'],
            'known_candidate_count':len(candidates),'outside_pattern_count':len(external),
            'outside_admitted_after_discovery':sorted(admitted),'outside_excluded_in_discovery':sorted(set(external)-set(admitted)),
            'known_survivor_ids':[c['id'] for c in known],'outside_survivor_ids':outside,
            'known_survivor_count':k,'outside_survivor_count':e,
            'discovery_discrepancies':{c['id']:c['discovery_discrepancies'] for c in candidates},
            'outside_discovery_discrepancies':rebuilt['outside_discrepancies'],
            'pending_validation_point_ids':pending,'validation_complete':not pending,
            'singleton_under_envelope':singleton,'external_guard_declared':True,
            'unique_supported_conditionally':singleton and proposal['discovery_complete'] and not pending,
            'reserved_consensus_predictions':consensus,'reserved_outcomes_used':False,'observations_acquired':False,
            'policy_chronology_verified':False,'validation_independence_verified':False,
            'discovery_error_bound_verified':False,'validation_error_bound_verified':False,
            'joint_error_budget_pooled':False,'outside_coverage_verified':False,
            'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
