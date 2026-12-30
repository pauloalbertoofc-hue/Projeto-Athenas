"""E-039: advisory contest of model coverage with explicit outside response sets."""
from __future__ import annotations
from functools import lru_cache
from .active_probe import read_transcript
from .audit_probe import read_contract as read_audit, JointPlanner, pair_objects
from .grouped_probe import EnvelopePlanner
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MODES=('optimal','greedy')
TARGETS=('coverage','content_decision','pair_decision')
MAX_PATTERNS=8


def read_contract(obj,pin):
    keys={'schema','kind','budget','probes','hypotheses','configurations','outside_patterns'}
    if not valid_sha(pin) or not isinstance(obj,dict) or set(obj)!=keys or obj['kind']!='finite_open_audit_probe':
        raise ValueError('Invalid open probe contract')
    known={k:obj[k] for k in keys-{'outside_patterns','kind'}}
    known['kind']='finite_audit_binary_probe'
    probes,hypotheses,channels,configs=read_audit(known,_digest(known))
    config_ids={c['id'] for c in configs}
    patterns=obj['outside_patterns']
    if not isinstance(patterns,list) or not 1<=len(patterns)<=MAX_PATTERNS:
        raise ValueError('Invalid outside patterns')
    seen=set()
    for p in patterns:
        if (not isinstance(p,dict) or set(p)!={'id','hypothesis','configuration','responses'}
                or not valid_id(p['id']) or p['id'] in seen
                or (p['hypothesis'] is not None and (not valid_id(p['hypothesis']) or p['hypothesis'] not in hypotheses))
                or (p['configuration'] is not None and (not valid_id(p['configuration']) or p['configuration'] not in config_ids))
                or (p['hypothesis'] is not None and p['configuration'] is not None)
                or not isinstance(p['responses'],dict) or set(p['responses'])!=set(probes)
                or any(x is not None and (type(x) is not int or x not in (0,1)) for x in p['responses'].values())):
            raise ValueError('Invalid outside response pattern')
        seen.add(p['id'])
    if _digest(obj)!=pin:raise ValueError('Open contract pin mismatch')
    return probes,hypotheses,channels,configs,patterns


def score_object(s):
    return {'coverage_ambiguity':s[0],'known_hypotheses':s[1],'known_pairs':s[2]}


class OpenPlanner(EnvelopePlanner):
    """Compile known worlds via frozen E-038, outside actual response words
    directly from partial patterns. Collapse the outside union for planning.
    """
    def __init__(self,probes,hypotheses,channels,configs,patterns):
        known=JointPlanner(probes,hypotheses,channels,configs)
        self.ids=known.ids
        self.probes=known.probes
        self.costs=known.costs
        self.channels=known.channels
        self.full=known.full
        self.all_words=known.all_words
        self.one=known.one
        self.outside_words={}
        for p in sorted(patterns,key=lambda x:x['id']):
            required=p['responses'];words=self.all_words
            for i,k in enumerate(self.probes):
                if required[k] is not None:
                    words &= self.one[i] if required[k] else self.all_words^self.one[i]
            self.outside_words[p['id']]=words
        # One collective outside target, so duplicate external signatures do not
        # increase weight or change the policy. The diagnostics remain per ID.
        self.words=(*known.words,self._union(self.outside_words.values()))
        self.compatible=lru_cache(None)(self._compatible)
        self.worst=lru_cache(None)(self._worst)
        self.guarantee=lru_cache(None)(self._guarantee)

    def known_pairs(self,filt):
        return [p for p,w in zip(self.ids,self.compatible(filt)[:-1]) if w]

    def outside_ids(self,filt):
        return [k for k,w in self.outside_words.items() if w&filt]

    def coverage(self,filt):
        a,b=bool(self.known_pairs(filt)),bool(self.compatible(filt)[-1])
        return 'ambiguous' if a and b else 'inside_only' if a else 'outside_only' if b else 'inconsistent'

    def score(self,filt):
        ps=self.known_pairs(filt)
        return int(bool(ps) and bool(self.compatible(filt)[-1])),len({h for h,c in ps}),len(ps)

    def terminal(self,filt):
        cov=self.coverage(filt)
        return cov in ('outside_only','inconsistent') or (cov=='inside_only' and len(self.known_pairs(filt))==1)

    def _worst(self,filt,t,budget):
        best=self.score(filt)
        if self.terminal(filt) or not t:return best
        for i in self.useful(filt,t):
            if self.costs[i]<=budget:
                best=min(best,self.child_worst(filt,t,budget,i))
        return best

    def labels(self,target):
        inside=[('inside',) if target=='coverage' else ('inside',h) if target=='content_decision'
                else ('inside',h,c) for h,c in self.ids]
        return [*inside,('outside',)]

    def _guarantee(self,filt,t,target):
        masks={}
        for l,w in zip(self.labels(target),self.compatible(filt)):
            if w:masks[l]=masks.get(l,0)|w
        if len(masks)<=1:return 0 if masks else None
        values=list(masks.values())
        if any(a&b for j,a in enumerate(values) for b in values[j+1:]):return None
        options=[]
        for i in self.useful(filt,t):
            costs=[self.guarantee(q,t^(1<<i),target) for q in self.branches(filt,i)]
            if all(c is not None for c in costs):options.append(self.costs[i]+max(costs))
        return min(options) if options else None

    def select(self,filt,t,budget,mode):
        choices=[i for i in self.useful(filt,t) if self.costs[i]<=budget]
        if not choices:return None
        if mode=='greedy':
            return min(choices,key=lambda i:(max(self.score(q) for q in self.branches(filt,i)),*self.greedy_key(filt,i)))
        return min(choices,key=lambda i:(self.child_worst(filt,t,budget,i),*self.greedy_key(filt,i)))

    def coverage_overlaps(self,filt):
        ws=self.compatible(filt);ext=ws[-1]
        return [{'known_pair':pair_objects([p])[0],'shared_response_count':(w&ext).bit_count()}
                for p,w in zip(self.ids,ws[:-1]) if w&ext]


def plan(contract,contract_pin,transcript,transcript_pin,mode='optimal'):
    if mode not in MODES:raise ValueError('Invalid open planning mode')
    probes,hypotheses,channels,configs,patterns=read_contract(contract,contract_pin)
    observations,spent=read_transcript(transcript,transcript_pin,contract_pin,probes,contract['budget'])
    eng=OpenPlanner(probes,hypotheses,channels,configs,patterns)
    filt,t=eng.all_words,eng.full
    budget=contract['budget']-spent
    for p,y in observations.items():
        i=eng.probes.index(p);filt=eng.filter(filt,i,y);t^=1<<i
    ps=eng.known_pairs(filt);outside=eng.outside_ids(filt);cov=eng.coverage(filt)
    hs=sorted({h for h,c in ps});cs=sorted({c for h,c in ps})
    gs={k:eng.guarantee(filt,t,k) for k in TARGETS}
    rec=None
    if cov=='outside_only':
        status='outside_only_under_declared_envelope'
    elif cov=='inconsistent':
        status='inconsistent_under_all_envelopes'
    elif cov=='inside_only' and len(ps)==1:
        status='identified_known_pair_under_envelope'
    else:
        i=eng.select(filt,t,budget,mode)
        if i is None:
            status='coverage_unresolved' if outside else 'known_pair_unresolved'
        else:
            status='request_observation'
            branches={}
            for y in (0,1):
                q=eng.filter(filt,i,y)
                branches[str(y)]={'coverage':eng.coverage(q),'known_pairs':pair_objects(eng.known_pairs(q)),
                    'outside_pattern_ids':eng.outside_ids(q),'possible_under_envelope':bool(eng.count(q))}
            rec={'probe':eng.probes[i],'channel':eng.channels[i],'cost':eng.costs[i],'branches':branches,
                 'optimal_residual_after_request':score_object(eng.child_worst(filt,t,budget,i))}
    return {'scope':'experimental_advisory_open_coverage_only','mode':mode,'status':status,
        'contract_sha256':contract_pin,'transcript_sha256':transcript_pin,'coverage':cov,
        'surviving_known_pairs':pair_objects(ps),'surviving_known_hypotheses':hs,'surviving_known_configurations':cs,
        'compatible_outside_pattern_ids':outside,'compatible_outside_annotations':[
            {k:p[k] for k in ('id','hypothesis','configuration')} for p in sorted(patterns,key=lambda p:p['id']) if p['id'] in outside],
        'known_pair_identified_conditionally':cov=='inside_only' and len(ps)==1,
        'known_hypothesis_identified_conditionally':cov=='inside_only' and len(hs)==1,
        'known_configuration_identified_conditionally':cov=='inside_only' and len(cs)==1,
        'outside_only_conditionally':cov=='outside_only','coverage_overlapping_known_pairs':eng.coverage_overlaps(filt),
        'observation_count':len(observations),'spent':spent,'remaining_budget':budget,
        'minimum_guaranteed_decision_costs':gs,'guaranteed_decision_within_budget':{k:v is not None and v<=budget for k,v in gs.items()},
        'optimal_worst_residual':score_object(eng.worst(filt,t,budget)),
        'remaining_accessible_probes':[p for i,p in enumerate(eng.probes) if t>>i&1],
        'recommendation':rec,'outside_family_complete_verified':False,'inside_error_bounds_verified':False,
        'observations_acquired':False,'hypothesis_truth_verified':False,'unknown_identity_verified':False}
