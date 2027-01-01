"""E-051: conditional property invariance across the full compatible Boolean universe."""
from __future__ import annotations

from copy import deepcopy
from .countermodel_planning import plan_validation,_Planner,_word_matches
from .induction import read_contract
from .portuguese import _digest
from .provenance import valid_sha,valid_id

KINDS=('point_is','count_in_range','parity_is','implies')


def _read_properties(policy,pin,dp,vp,points):
    if (not valid_sha(pin) or not isinstance(policy,dict)
            or set(policy)!={'schema','kind','joint_design_sha256','validation_policy_sha256','properties'}
            or type(policy['schema']) is not int or policy['schema']!=1
            or policy['kind']!='partial_property_policy' or policy['joint_design_sha256']!=dp
            or policy['validation_policy_sha256']!=vp or not isinstance(policy['properties'],list)
            or not 1<=len(policy['properties'])<=64 or _digest(policy)!=pin):
        raise ValueError('Invalid or unbound E-051 property policy')
    ids=set();definitions=set()
    def valid_point(p):return valid_id(p) and p in points
    def bit(x):return type(x) is int and x in (0,1)
    for row in policy['properties']:
        if not isinstance(row,dict) or not valid_id(row.get('id')) or row['id'] in ids or row.get('kind') not in KINDS:
            raise ValueError('Invalid property identity or kind')
        kind=row['kind']
        if kind=='point_is':
            valid=(set(row)=={'id','kind','point','value'} and valid_point(row['point']) and bit(row['value']))
        elif kind=='implies':
            valid=(set(row)=={'id','kind','antecedent','consequent'} and valid_point(row['antecedent'])
                   and valid_point(row['consequent']) and row['antecedent']!=row['consequent'])
        else:
            required={'id','kind','points','lower','upper'} if kind=='count_in_range' else {'id','kind','points','value'}
            valid=(set(row)==required and isinstance(row['points'],list) and 2<=len(row['points'])<=len(points)
                   and all(valid_point(p) for p in row['points']) and row['points']==sorted(set(row['points'])))
            if valid:
                if kind=='parity_is':valid=bit(row['value'])
                else:
                    lo,hi=row['lower'],row['upper'];n=len(row['points'])
                    valid=(type(lo) is int and type(hi) is int and 0<=lo<=hi<=n and (lo,hi)!=(0,n))
        if not valid:raise ValueError('Invalid or trivial finite property definition')
        signature=_digest({k:v for k,v in row.items() if k!='id'})
        if signature in definitions:raise ValueError('Duplicate property definition')
        definitions.add(signature);ids.add(row['id'])
    return policy['properties']


class _Masks:
    def __init__(self,ids):
        self.ids=ids;self.all=(1<<(1<<len(ids)))-1
        self.ones={p:_word_matches(len(ids),i) for i,p in enumerate(ids)}
        self.counts={}

    def count_layers(self,points):
        key=tuple(points)
        if key not in self.counts:
            layers=(self.all,)
            for p in points:
                one=self.ones[p];zero=self.all^one;new=[0]*(len(layers)+1)
                for j,layer in enumerate(layers):
                    new[j]|=layer&zero;new[j+1]|=layer&one
                layers=tuple(new)
            self.counts[key]=layers
        return self.counts[key]

    def truth(self,row):
        k=row['kind']
        if k=='point_is':
            one=self.ones[row['point']]
            return one if row['value']==1 else self.all^one
        if k=='implies':return (self.all^self.ones[row['antecedent']])|self.ones[row['consequent']]
        if k=='parity_is':
            parity=0
            for p in row['points']:parity^=self.ones[p]
            return parity if row['value']==1 else self.all^parity
        return sum(self.count_layers(row['points'])[row['lower']:row['upper']+1])


def _unanimity(yes,no):
    if yes and not no:return 1
    if no and not yes:return 0
    return None


def assess(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
           proposal,proposal_pin,validation_policy,validation_policy_pin,transcript,transcript_pin,
           property_policy,property_policy_pin):
    _,points,_=read_contract(contract,contract_pin)
    props=_read_properties(property_policy,property_policy_pin,design_pin,validation_policy_pin,points)
    replay=plan_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                           proposal,proposal_pin,validation_policy,validation_policy_pin,transcript,transcript_pin)
    return _assess_replay(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                          proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,
                          props,property_policy_pin,replay)


def _assess_replay(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                   proposal,proposal_pin,validation_policy_pin,transcript,transcript_pin,props,property_policy_pin,
                   replay,additional_pins=None):
    # Replay is already validated by the caller; only the world transition and
    # the full-universe certificate rule are shared with subsequent planners.
    engine=_Planner(contract,contract_pin,design,design_pin,discovery_transcript,proposal,replay['mode'])
    try:
        state=engine.full
        for o in transcript['observations']:
            state=engine.transition(state,engine.ids.index(o['point']),o['observed'])
        universe=sum(state[0])
        classes={'internal':universe&engine.known_mask,
                 'declared_external':universe&engine.outside_mask&~engine.residual_mask,
                 'residual':universe&engine.residual_mask}
        expected={'internal':replay['internal_compatible_count'],'declared_external':replay['declared_external_compatible_count'],
                  'residual':replay['residual_compatible_count']}
        actual={name:mask.bit_count() for name,mask in classes.items()}
        if actual!=expected or universe.bit_count()!=replay['compatible_table_count']:
            raise ValueError('Property universe disagrees with E-047 residual audit')
        masks=_Masks(engine.all_ids)
        terminal=replay['next_observation'] is None
        pins={'contract_sha256':contract_pin,'joint_design_sha256':design_pin,
              'discovery_transcript_sha256':discovery_transcript_pin,'proposal_sha256':proposal_pin,
              'validation_policy_sha256':validation_policy_pin,'validation_binding_sha256':replay['binding_sha256'],
              'validation_transcript_sha256':transcript_pin,'property_policy_sha256':property_policy_pin}
        if additional_pins:pins.update(additional_pins)
        def witness(mask):
            if not mask:return None
            word=(mask&-mask).bit_length()-1
            name=next(k for k,v in classes.items() if v&(1<<word))
            return {'classification':name,'table':{p:(word>>i)&1 for i,p in enumerate(engine.all_ids)}}
        results=[]
        for prop in props:
            truth=masks.truth(prop)
            yes=universe&truth;no=universe&(masks.all^truth)
            counts={name:{'true':(yes&mask).bit_count(),'false':(no&mask).bit_count()} for name,mask in classes.items()}
            value=_unanimity(yes,no)
            internal=_unanimity(counts['internal']['true'],counts['internal']['false'])
            decision=('await_validation' if not terminal else 'conditional_property_supported' if value==1 else
                      'conditional_property_refuted' if value==0 else 'abstain')
            certificate_data={'property':deepcopy(prop),'invariant_value':value,'true_table_count':yes.bit_count(),
                              'false_table_count':no.bit_count(),'class_counts':counts,
                              'true_witness':witness(yes),'false_witness':witness(no)}
            row={**certificate_data,'decision':decision,'internal_only_invariant_value':internal,
                 'internal_only_unanimity_not_certified':internal is not None and value is None,
                 'certificate_sha256':_digest({'schema':1,'kind':'conditional_partial_property_certificate',**pins,**certificate_data})
                 if terminal and value is not None else None}
            results.append(row)
        return {'scope':'experimental_advisory_partial_property_certification_only',**pins,
                'status':'terminal_property_assessment' if terminal else 'await_validation',
                'membership_decision_unchanged':replay['decision'],
                'conditional_membership_accepted_by_rule':replay['conditional_membership_accepted_by_rule'],
                'validation_status':replay['status'],'next_observation':deepcopy(replay['next_observation']),
                'universe_table_count':replay['universe_table_count'],'compatible_table_count':universe.bit_count(),
                'compatible_class_counts':actual,'property_count':len(results),
                'terminal_certified_property_count':sum(r['certificate_sha256'] is not None for r in results),
                'conditional_supported_count':sum(r['decision']=='conditional_property_supported' for r in results),
                'conditional_refuted_count':sum(r['decision']=='conditional_property_refuted' for r in results),
                'abstained_count':sum(r['decision']=='abstain' for r in results),'properties':results,
                'membership_guard_changed':False,'operational_policy_changed':False,'property_policy_chronology_verified':False,
                'scientific_acceptance':False,'observations_acquired':False,'reserved_outcomes_used':False,
                'outside_coverage_verified':False,'unknown_probability_estimated':False,'validation_independence_verified':False,
                'discovery_error_bound_verified':False,'validation_error_bound_verified':False,
                'hypothesis_truth_verified':False,'new_hypothesis_promoted':False,'property_promoted_to_fact':False}
    finally:engine.optimum.cache_clear()
