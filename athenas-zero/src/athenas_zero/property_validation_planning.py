"""E-052: exact prospective property minimax, with the unchanged E-047 guard."""
from __future__ import annotations

from functools import lru_cache
from .countermodel_planning import _Planner,prepare as prepare_baseline,_replay_validation
from .partial_property_certification import _Masks,_read_properties,_assess_replay
from .induction import read_contract
from .portuguese import _digest
from .provenance import valid_sha

SCORE_ORDER=('unresolved_properties','outside_family','residual','outside_patterns','internal')


def _prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
             proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
             planner_policy,planner_policy_pin):
    base=prepare_baseline(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                          proposal,proposal_pin,validation_policy,validation_policy_pin)
    if base['mode']!='countermodel_minimax':
        raise ValueError('E-052 requires the E-047 full-universe comparator')
    _,points,_=read_contract(contract,contract_pin)
    props=_read_properties(property_policy,property_policy_pin,design_pin,validation_policy_pin,points)
    expected={'schema':1,'kind':'property_validation_planner_policy','joint_design_sha256':design_pin,
              'validation_policy_sha256':validation_policy_pin,'property_policy_sha256':property_policy_pin,
              'mode':'property_minimax'}
    if (not valid_sha(planner_policy_pin) or not isinstance(planner_policy,dict)
            or type(planner_policy.get('schema')) is not int or planner_policy!=expected
            or _digest(planner_policy)!=planner_policy_pin):
        raise ValueError('Invalid or unbound E-052 planner policy')
    binding={**base['binding'],'kind':'property_validation_binding','property_policy_sha256':property_policy_pin,
             'planner_policy_sha256':planner_policy_pin,'score_order':list(SCORE_ORDER)}
    prepared={**base,'scope':'experimental_advisory_property_validation_binding_only','mode':'property_minimax',
              'binding':binding,'binding_sha256':_digest(binding),'baseline_binding_sha256':base['binding_sha256'],
              'property_policy_sha256':property_policy_pin,'planner_policy_sha256':planner_policy_pin,
              'property_count':len(props),'reserved_outcomes_used':False,'observations_acquired':False,
              'membership_guard_changed':False,'scientific_acceptance':False}
    return prepared,props


def prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
            proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
            planner_policy,planner_policy_pin):
    prepared,_=_prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                        proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
                        planner_policy,planner_policy_pin)
    return prepared


class _PropertyPlanner(_Planner):
    def __init__(self,contract,contract_pin,design,design_pin,discovery_transcript,proposal,props):
        # _Planner's countermodel mode supplies the exact E-047 secondary score
        # and the committed stop/affordability rule.
        super().__init__(contract,contract_pin,design,design_pin,discovery_transcript,proposal,'countermodel_minimax')
        masks=_Masks(self.all_ids)
        self.predicates=tuple(masks.truth(p) for p in props)
        self.unresolved=lru_cache(None)(self._unresolved)

    def _unresolved(self,worlds):
        # Empty compatibility cannot certify anything.
        if not worlds:return len(self.predicates)
        return sum(bool(worlds&m) and bool(worlds&~m) for m in self.predicates)

    def score(self,state):
        return (self.unresolved(sum(state[0])),*super().score(state))


def plan(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
         proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
         planner_policy,planner_policy_pin,transcript,transcript_pin):
    prepared,props=_prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                            proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
                            planner_policy,planner_policy_pin)
    def diagnostics(engine,state,remaining,balance):
        try:
            options=engine.choices(state,remaining,balance)
            candidates=[]
            for i in options:
                branches=[]
                for bit in (0,1):
                    child=engine.transition(state,i,bit)
                    branches.append({'observed':bit,'immediate_score':list(engine.score(child)),
                                     'optimal_terminal_score':list(engine.optimum(child,remaining^(1<<i),balance-engine.costs[i]))})
                candidates.append({'point':engine.ids[i],'cost':engine.costs[i],'branches':branches,
                                   'worst_terminal_score':max(b['optimal_terminal_score'] for b in branches)})
            worst=engine.optimum(state,remaining,balance)
            return {'score_order':list(SCORE_ORDER),'current_unresolved_properties':engine.score(state)[0],
                    'minimax_guaranteed_certified_count_under_model':len(props)-worst[0],
                    'candidate_observations':candidates}
        finally:engine.unresolved.cache_clear()
    engine=_PropertyPlanner(contract,contract_pin,design,design_pin,discovery_transcript,proposal,props)
    try:
        replay=_replay_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                              proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,prepared,
                              lambda _: engine,diagnostics)
    finally:
        engine.unresolved.cache_clear();engine.optimum.cache_clear()
    result=_assess_replay(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                          proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,props,property_policy_pin,
                          replay,{'planner_policy_sha256':planner_policy_pin})
    # In pending prefixes, certificates stay absent even when an invariant is known.
    return {'scope':'experimental_advisory_property_validation_planning_only',
            'planning':{**replay,'scope':'experimental_advisory_property_validation_replay_only'},
            'property_assessment':result,'planner_policy_sha256':planner_policy_pin,
            'property_policy_sha256':property_policy_pin,'baseline_binding_sha256':prepared['baseline_binding_sha256'],
            'membership_guard_changed':False,'operational_policy_changed':False,
            'scientific_acceptance':False,'observations_acquired':False,'reserved_outcomes_used':False,
            'new_hypothesis_promoted':False,'property_promoted_to_fact':False,
            'planner_policy_chronology_verified':False}
