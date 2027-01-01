"""E-053: exact worst-case cost/coverage frontier and committed voluntary stop."""
from __future__ import annotations

from functools import lru_cache
from .countermodel_planning import _replay_validation
from .property_validation_planning import _prepare as prepare_property,_PropertyPlanner
from .partial_property_certification import _assess_replay
from .portuguese import _digest
from .provenance import valid_sha

MODES=('preserve_maximum_floor','explicit_floor')
# Guarded designs have integer budgets in [0,40].
INF=41


def _frontier(costs):
    """Non-dominated (additional cost, guaranteed property count) breakpoints."""
    by_cost={}
    for q,c in enumerate(costs):
        if c<INF:by_cost[c]=q
    out=[]
    for c,q in sorted(by_cost.items()):
        if not out or q>out[-1]['guaranteed_certified_count']:
            out.append({'worst_additional_cost':c,'guaranteed_certified_count':q})
    return out


class _CostPlanner(_PropertyPlanner):
    def __init__(self,contract,contract_pin,design,design_pin,discovery_transcript,proposal,props):
        super().__init__(contract,contract_pin,design,design_pin,discovery_transcript,proposal,props)
        self.target=None
        self.cost_vector=lru_cache(None)(self._cost_vector)

    def certified(self,state):return len(self.predicates)-self.unresolved(sum(state[0]))

    def candidate_costs(self,state,remaining,balance,i):
        children=[self.cost_vector(self.transition(state,i,y),remaining^(1<<i),balance-self.costs[i]) for y in (0,1)]
        return tuple(min(INF,self.costs[i]+max(a,b)) for a,b in zip(*children))

    def _cost_vector(self,state,remaining,balance):
        q=self.certified(state)
        costs=[0]*(q+1)+[INF]*(len(self.predicates)-q)
        for i in self.choices(state,remaining,balance):
            vector=self.candidate_costs(state,remaining,balance,i)
            costs=[min(a,b) for a,b in zip(costs,vector)]
        return tuple(costs)

    def _optimum(self,state,remaining,balance):
        if self.target is None:raise ValueError('E-053 target not bound')
        return (self.cost_vector(state,remaining,balance)[self.target],)

    def choose(self,state,remaining,balance):
        if self.target is None:raise ValueError('E-053 target not bound')
        if self.certified(state)>=self.target:return None
        options=[(self.candidate_costs(state,remaining,balance,i)[self.target],i)
                 for i in self.choices(state,remaining,balance)]
        feasible=[(cost,i) for cost,i in options if cost<INF]
        if not feasible:raise ValueError('Committed E-053 floor is unreachable')
        # First minimize worst cost, then use the E-052 immediate score, cost and ID.
        return min(feasible,key=lambda x:(x[0],max(self.score(self.transition(state,x[1],y)) for y in (0,1)),
                                           self.costs[x[1]],self.ids[x[1]]))[1]

    def clear(self):
        self.cost_vector.cache_clear();self.optimum.cache_clear();self.unresolved.cache_clear()


def _prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
             proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
             planner_policy,planner_policy_pin,cost_policy,cost_policy_pin):
    prior,props=prepare_property(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                               proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
                               planner_policy,planner_policy_pin)
    if (not valid_sha(cost_policy_pin) or not isinstance(cost_policy,dict)
            or set(cost_policy)!={'schema','kind','joint_design_sha256','planner_policy_sha256','mode','target_count'}
            or type(cost_policy['schema']) is not int or cost_policy['schema']!=1
            or cost_policy['kind']!='property_cost_policy' or cost_policy['joint_design_sha256']!=design_pin
            or cost_policy['planner_policy_sha256']!=planner_policy_pin or cost_policy['mode'] not in MODES
            or _digest(cost_policy)!=cost_policy_pin):
        raise ValueError('Invalid or unbound E-053 cost policy')
    requested=cost_policy['target_count'];mode=cost_policy['mode']
    if (mode=='preserve_maximum_floor' and requested is not None or
        mode=='explicit_floor' and (type(requested) is not int or not 0<=requested<=len(props))):
        raise ValueError('Invalid E-053 target count')
    engine=_CostPlanner(contract,contract_pin,design,design_pin,discovery_transcript,proposal,props)
    try:
        vector=engine.cost_vector(engine.full,engine.remaining,design['validation']['budget'])
        frontier=_frontier(vector);maximum=frontier[-1]['guaranteed_certified_count']
        target=maximum if mode=='preserve_maximum_floor' else requested
        if vector[target]>=INF:raise ValueError('Requested property floor is infeasible under committed budget and guard')
        engine.target=target
        binding={k:v for k,v in prior['binding'].items() if k!='score_order'}
        binding.update({'kind':'property_cost_binding','property_validation_binding_sha256':prior['binding_sha256'],
                        'cost_policy_sha256':cost_policy_pin,'target_count':target,
                        'objective':'minimum_worst_additional_cost_for_floor','voluntary_stop_membership':'abstain'})
        prepared={**prior,'scope':'experimental_advisory_property_cost_binding_only','mode':'property_cost_minimax',
                  'binding':binding,'binding_sha256':_digest(binding),'property_validation_binding_sha256':prior['binding_sha256'],
                  'cost_policy_sha256':cost_policy_pin,'target_count':target,'cost_policy_mode':mode,
                  'maximum_guaranteed_certified_count':maximum,'minimum_worst_case_cost':vector[target],
                  'root_frontier':frontier,'target_feasible':True,'early_stop_membership_abstains':True}
        return prepared,props,engine
    except Exception:
        engine.clear()
        raise


def prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
            proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
            planner_policy,planner_policy_pin,cost_policy,cost_policy_pin):
    prepared,_,engine=_prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                       proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
                       planner_policy,planner_policy_pin,cost_policy,cost_policy_pin)
    engine.clear()
    return prepared


def plan(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
         proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
         planner_policy,planner_policy_pin,cost_policy,cost_policy_pin,transcript,transcript_pin):
    prepared,props,engine=_prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                        proposal,proposal_pin,validation_policy,validation_policy_pin,property_policy,property_policy_pin,
                        planner_policy,planner_policy_pin,cost_policy,cost_policy_pin)
    def diagnostics(engine,state,remaining,balance):
        vector=engine.cost_vector(state,remaining,balance)
        certified=engine.certified(state);target=engine.target
        candidates=[]
        for i in engine.choices(state,remaining,balance):
            bs=[]
            for y in (0,1):
                child=engine.transition(state,i,y)
                cost=engine.cost_vector(child,remaining^(1<<i),balance-engine.costs[i])[target]
                bs.append({'observed':y,'immediate_certified_count':engine.certified(child),
                           'minimum_worst_additional_cost_after_observation':cost if cost<INF else None})
            cost=engine.candidate_costs(state,remaining,balance,i)[target]
            candidates.append({'point':engine.ids[i],'cost':engine.costs[i],'branches':bs,
                               'worst_additional_cost_for_target':cost if cost<INF else None})
        frontier=_frontier(vector)
        return {'target_count':target,'current_invariant_count':certified,'target_reached':certified>=target,
                'minimum_worst_additional_cost':vector[target] if vector[target]<INF else None,
                'maximum_guaranteed_certified_count_from_prefix':frontier[-1]['guaranteed_certified_count'],
                'remaining_cost_coverage_frontier':frontier,'candidate_observations':candidates,
                'candidate_observations_are_hypothetical_after_target':certified>=target and bool(candidates),
                'voluntary_stop':certified>=target and bool(candidates)}
    try:
        replay=_replay_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                                 proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,prepared,
                                 lambda _:engine,diagnostics)
        if replay['voluntary_stop']!=(replay['status']=='voluntary_stop'):
            raise ValueError('E-053 stop disagrees with shared guard')
        if replay['next_observation'] is None and not replay['target_reached']:
            raise ValueError('E-053 ended without its committed floor')
        if replay['minimum_worst_additional_cost'] is None or (replay['spent']+replay['minimum_worst_additional_cost']>
                                                               prepared['minimum_worst_case_cost']):
            raise ValueError('E-053 violated committed worst-cost certificate')
        if replay['voluntary_stop']:
            replay['status']='property_target_reached'
        replay.pop('minimax_worst_terminal_score')
    finally:engine.clear()
    assessed=_assess_replay(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                           proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,props,property_policy_pin,
                           replay,{'planner_policy_sha256':planner_policy_pin,'cost_policy_sha256':cost_policy_pin})
    if replay['next_observation'] is None and assessed['terminal_certified_property_count']<prepared['target_count']:
        raise ValueError('E-053 terminal certificates disagree with cost planner')
    return {'scope':'experimental_advisory_property_cost_planning_only',
            'planning':{**replay,'scope':'experimental_advisory_property_cost_replay_only'},
            'property_assessment':assessed,'cost_policy_sha256':cost_policy_pin,'planner_policy_sha256':planner_policy_pin,
            'property_policy_sha256':property_policy_pin,'property_validation_binding_sha256':prepared['property_validation_binding_sha256'],
            'root_frontier':prepared['root_frontier'],'root_maximum_guaranteed_certified_count':prepared['maximum_guaranteed_certified_count'],
            'root_minimum_worst_case_cost':prepared['minimum_worst_case_cost'],'cost_policy_mode':prepared['cost_policy_mode'],
            'membership_guard_relaxed':False,'early_stop_membership_abstains':True,'operational_policy_changed':False,
            'scientific_acceptance':False,'observations_acquired':False,'reserved_outcomes_used':False,
            'new_hypothesis_promoted':False,'property_promoted_to_fact':False,'cost_policy_chronology_verified':False}
