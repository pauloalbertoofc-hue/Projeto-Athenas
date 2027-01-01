"""E-047: prospective validation planning over the finite countermodel universe."""
from __future__ import annotations

from functools import lru_cache
from .guarded_discovery import plan as discovery_plan,read_design
from .induction import read_contract,compile_candidates
from .portuguese import _digest
from .provenance import valid_sha,valid_id
from .robust_validation import coverage
from .residual_abstention import _audit_universe,_encode

MODES=('envelope_minimax','countermodel_minimax')


def _read_policy(policy,pin,design_pin):
    if (not valid_sha(pin) or not isinstance(policy,dict)
            or set(policy)!={'schema','kind','joint_design_sha256','mode'}
            or type(policy['schema']) is not int or policy['schema']!=1
            or policy['kind']!='countermodel_validation_policy'
            or policy['joint_design_sha256']!=design_pin or policy['mode'] not in MODES
            or _digest(policy)!=pin):
        raise ValueError('Invalid or unbound countermodel policy')
    return policy['mode']


def prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
            proposal,proposal_pin,policy,policy_pin):
    mode=_read_policy(policy,policy_pin,design_pin)
    rebuilt=discovery_plan(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin)
    if (rebuilt['proposal'] is None or not valid_sha(proposal_pin) or not isinstance(proposal,dict)
            or proposal!=rebuilt['proposal'] or _digest(proposal)!=proposal_pin
            or rebuilt['proposal_sha256']!=proposal_pin):
        raise ValueError('E-047 requires full terminal E-045 discovery proposal')
    if design['validation']['strategy']!='minimax':
        raise ValueError('E-047 compares minimax validation designs only')
    binding={'schema':1,'kind':'countermodel_validation_binding','joint_design_sha256':design_pin,
             'proposal_sha256':proposal_pin,'policy_sha256':policy_pin,**design['validation']}
    return {'scope':'experimental_advisory_countermodel_binding_only','mode':mode,'binding':binding,
            'binding_sha256':_digest(binding),'discovery_spent':rebuilt['spent'],
            'policy_chronology_verified':False,'new_hypothesis_promoted':False}


def _word_matches(n,index):
    """Bit w denotes full Boolean table w, bit index denotes one point."""
    size=(1<<n)//8
    if index<3:
        raw=bytes((0xaa,0xcc,0xf0)[index:index+1])*size
    else:
        block=1<<(index-3)
        raw=(b'\0'*block+b'\xff'*block)*(size//(2*block))
    return int.from_bytes(raw,'little')


def _transition(layers,mask):
    return tuple((layer&mask)|(layers[j-1]&~mask if j else 0) for j,layer in enumerate(layers))


class _Planner:
    def __init__(self,contract,contract_pin,design,design_pin,discovery_transcript,proposal,mode):
        fs,points,bases=read_contract(contract,contract_pin)
        roles,external=read_design(design,design_pin,contract_pin,points)
        self.all_ids=tuple(sorted(points));n=len(self.all_ids)
        self.all_mask=(1<<(1<<n))-1
        ones={p:_word_matches(n,i) for i,p in enumerate(self.all_ids)}
        full_matches={p:(self.all_mask^m,m) for p,m in ones.items()}
        family=compile_candidates(fs,points,bases,{},contract['max_degree'],contract['max_terms'],'structured')
        self.known_mask=sum(1<<_encode(c['predictions'],self.all_ids) for c in family)
        declared_mask=0
        for table in external.values():
            match=self.all_mask
            for p,y in table.items():
                if y is not None:match&=full_matches[p][y]
            declared_mask|=match
        self.outside_mask=self.all_mask^self.known_mask
        self.residual_mask=self.outside_mask&~declared_mask
        dcap=design['discovery']['max_errors'];vcap=design['validation']['max_errors']
        d=(self.all_mask,)+(0,)*dcap
        for o in discovery_transcript['observations']:
            d=_transition(d,full_matches[o['point']][o['observed']])
        admitted=sum(d)
        self.ids=tuple(sorted(design['validation']['costs']))
        self.costs=tuple(design['validation']['costs'][p] for p in self.ids)
        self.external_ids=tuple(row['id'] for row in proposal['outside_survivors'])
        self.external_ids=tuple(sorted(self.external_ids))
        ext=[external[name] for name in self.external_ids]
        self.matches=tuple(full_matches[p] for p in self.ids)
        self.ext_matches=tuple(tuple(sum(1<<j for j,t in enumerate(ext) if t[p] is None or t[p]==y)
                                     for y in (0,1)) for p in self.ids)
        self.full=((admitted,)+(0,)*vcap,((1<<len(ext))-1,)+(0,)*vcap)
        self.remaining=(1<<len(self.ids))-1
        self.mode=mode
        self.optimum=lru_cache(None)(self._optimum)

    def transition(self,state,i,y):
        return _transition(state[0],self.matches[i][y]),_transition(state[1],self.ext_matches[i][y])

    def counts(self,state):
        worlds=sum(state[0]);ext=sum(state[1])
        return ((worlds&self.known_mask).bit_count(),ext.bit_count(),
                (worlds&self.outside_mask).bit_count(),(worlds&self.residual_mask).bit_count())

    def score(self,state):
        k,e,o,r=self.counts(state)
        return (int(bool(k and e)),k) if self.mode=='envelope_minimax' else (o,r,e,k)

    def choices(self,state,remaining,balance):
        k,e,_,_=self.counts(state)
        return [i for i,c in enumerate(self.costs) if remaining&(1<<i) and c<=balance] if k or e else []

    def future(self,state,remaining,balance,i):
        return max(self.optimum(self.transition(state,i,y),remaining^(1<<i),balance-self.costs[i]) for y in (0,1))

    def _optimum(self,state,remaining,balance):
        options=self.choices(state,remaining,balance)
        return min(self.future(state,remaining,balance,i) for i in options) if options else self.score(state)

    def choose(self,state,remaining,balance):
        options=self.choices(state,remaining,balance)
        return min(options,key=lambda i:(self.future(state,remaining,balance,i),
                                         max(self.score(self.transition(state,i,y)) for y in (0,1)),
                                         self.costs[i],self.ids[i])) if options else None


def plan_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                    proposal,proposal_pin,policy,policy_pin,transcript,transcript_pin):
    prepared=prepare(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                     proposal,proposal_pin,policy,policy_pin)
    return _replay_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                              proposal,proposal_pin,policy_pin,transcript,transcript_pin,prepared,
                              lambda mode:_Planner(contract,contract_pin,design,design_pin,discovery_transcript,proposal,mode))


def _replay_validation(contract,contract_pin,design,design_pin,discovery_transcript,discovery_transcript_pin,
                       proposal,proposal_pin,policy_pin,transcript,transcript_pin,prepared,engine_factory,diagnostics=None):
    # Shared strict transcript replay and E-047 membership guard. A new planner
    # can change the sequence, never the terminal acceptance condition.
    binding=prepared['binding'];bp=prepared['binding_sha256'];mode=prepared['mode']
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict)
            or set(transcript)!={'schema','design_sha256','observations'} or type(transcript['schema']) is not int
            or transcript['schema']!=1 or transcript['design_sha256']!=bp
            or not isinstance(transcript['observations'],list)
            or len(transcript['observations'])>len(binding['costs']) or _digest(transcript)!=transcript_pin):
        raise ValueError('Invalid or unbound countermodel transcript')
    engine=engine_factory(mode)
    state,remaining,balance=engine.full,engine.remaining,binding['budget']
    steps=[]
    try:
        for o in transcript['observations']:
            if (not isinstance(o,dict) or set(o)!={'point','observed'} or not valid_id(o['point'])
                    or type(o['observed']) is not int or o['observed'] not in (0,1)):
                raise ValueError('Invalid countermodel observation')
            i=engine.choose(state,remaining,balance)
            if i is None or o['point']!=engine.ids[i]:
                raise ValueError('Observation violates committed countermodel policy or terminal state')
            state=engine.transition(state,i,o['observed']);remaining^=1<<i;balance-=engine.costs[i]
            k,e,out,res=engine.counts(state)
            steps.append({**o,'cost':engine.costs[i],'known_remaining':k,'outside_patterns_remaining':e,
                          'outside_family_remaining':out,'residual_remaining':res})
        k,e,out,res=engine.counts(state)
        pending=[p for j,p in enumerate(engine.ids) if remaining&(1<<j)]
        i=engine.choose(state,remaining,balance);rec=None
        if i is not None:
            branches=[]
            for y in (0,1):
                kk,ee,oo,rr=engine.counts(engine.transition(state,i,y))
                branches.append({'observed':y,'known_remaining':kk,'outside_patterns_remaining':ee,
                                 'outside_family_remaining':oo,'residual_remaining':rr})
            rec={'point':engine.ids[i],'cost':engine.costs[i],'branches':branches}
        worst=list(engine.optimum(state,remaining,balance))
        alive=sum(state[0]);emask=sum(state[1])
        known=[c['id'] for c in proposal['candidates'] if alive&(1<<_encode(c['predictions'],engine.all_ids))]
        external=[p for j,p in enumerate(engine.external_ids) if emask&(1<<j)]
        audit=_audit_universe(contract,contract_pin,design,design_pin,discovery_transcript,transcript)
        if (k!=len(known) or e!=len(external) or k!=audit['internal_compatible_count']
                or out!=audit['outside_family_compatible_count'] or res!=audit['residual_compatible_count']):
            raise ValueError('Countermodel state disagrees with exhaustive residual audit')
        if audit['declared_external_compatible_count'] and not e:
            raise ValueError('Declared compatibility disagrees with pattern survival')
        # A prospective cost policy can stop with admissible observations left,
        # but it cannot use that option to create an E-047 membership acceptance.
        voluntary_stop=rec is None and bool(engine.choices(state,remaining,balance))
        accept=rec is None and not voluntary_stop and coverage(k,e)=='known_only' and res==0 and out==0
        status=('request_observation' if rec is not None else 'voluntary_stop' if voluntary_stop else 'no_compatible_alternative' if not(k or e)
                else 'validation_complete' if not pending else 'budget_exhausted')
        decision='await_observation' if rec is not None else 'conditional_membership_supported' if accept else 'abstain'
        result={**audit,'scope':'experimental_advisory_countermodel_validation_only','mode':mode,
                'contract_sha256':contract_pin,'joint_design_sha256':design_pin,'proposal_sha256':proposal_pin,
                'discovery_transcript_sha256':discovery_transcript_pin,'policy_sha256':policy_pin,
                'binding_sha256':bp,'transcript_sha256':transcript_pin,'coverage':coverage(k,e),'status':status,
                'discovery_spent':prepared['discovery_spent'],'spent':binding['budget']-balance,'balance':balance,
                'known_survivor_ids':known,'outside_survivor_ids':external,'pending_validation_point_ids':pending,
                'known_survivor_count':k,'outside_survivor_count':e,'steps':steps,'next_observation':rec,
                'minimax_worst_terminal_score':worst,'decision':decision,'conditional_membership_accepted_by_rule':accept,
                'validation_complete':not pending,'scientific_acceptance':False,'outside_coverage_verified':False,
                'unknown_probability_estimated':False,'reserved_outcomes_used':False,'observations_acquired':False,
                'policy_chronology_verified':False,'validation_independence_verified':False,
                'discovery_error_bound_verified':False,'validation_error_bound_verified':False,
                'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
        if diagnostics is not None:result.update(diagnostics(engine,state,remaining,balance))
        return result
    finally:engine.optimum.cache_clear()
