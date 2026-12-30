"""E-038: advisory joint content and source-configuration investigation."""
from __future__ import annotations
from functools import lru_cache
from .active_probe import read_contract as read_ideal, read_transcript
from .topology_probe import read_contract as read_topology
from .grouped_probe import EnvelopePlanner
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MODES = ('optimal', 'greedy', 'audit_first')
TARGETS = ('hypothesis', 'configuration', 'pair')


def read_contract(obj, pin):
    keys = {'schema','kind','budget','probes','hypotheses','configurations'}
    if (not valid_sha(pin) or not isinstance(obj,dict) or set(obj)!=keys
            or obj['kind']!='finite_audit_binary_probe' or not isinstance(obj['probes'],list)
            or not 2<=len(obj['probes'])<=8):
        raise ValueError('Invalid audit probe contract')
    channels={}
    content=[]; audits=[]
    for p in obj['probes']:
        if (not isinstance(p,dict) or set(p)!={'id','cost','available','channel'}
                or not valid_id(p['id']) or p['id'] in channels or p['channel'] not in ('content','audit')):
            raise ValueError('Invalid audit probe channel')
        channels[p['id']]=p['channel']
        (content if p['channel']=='content' else audits).append({k:p[k] for k in ('id','cost','available')})
    if not content or not audits or not isinstance(obj['configurations'],list) or not 1<=len(obj['configurations'])<=4:
        raise ValueError('Both channels and valid configurations are required')
    configs=[]
    audit_hypotheses=[]
    for c in obj['configurations']:
        if (not isinstance(c,dict) or set(c)!={'id','content_max_errors','audit_max_errors','total_max_errors','groups','audit_predictions'}
                or type(c['audit_max_errors']) is not int or not 0<=c['audit_max_errors']<=2
                or type(c['total_max_errors']) is not int or not 0<=c['total_max_errors']<=4):
            raise ValueError('Invalid audit configuration')
        configs.append({'id':c['id'],'global_max_errors':c['content_max_errors'],'groups':c['groups']})
        audit_hypotheses.append({'id':c['id'],'predictions':c['audit_predictions']})
    topology={'schema':obj['schema'],'kind':'finite_topology_binary_probe','budget':obj['budget'],
              'probes':content,'hypotheses':obj['hypotheses'],'configurations':configs}
    p,h,_=read_topology(topology,_digest(topology))
    audit={'schema':obj['schema'],'kind':'finite_binary_probe','budget':obj['budget'],'probes':audits,'hypotheses':audit_hypotheses}
    a,_=read_ideal(audit,_digest(audit))
    if _digest(obj)!=pin:
        raise ValueError('Audit contract pin mismatch')
    return {**p,**a},h,channels,obj['configurations']


class JointPlanner(EnvelopePlanner):
    """Compile complete admissible response words per (hypothesis, config).
    Reuse frozen E-036 bitset filtering and greedy volume, not its objective.
    """
    def __init__(self,probes,hypotheses,channels,configs):
        self.ids=tuple((h,c['id']) for h in sorted(hypotheses) for c in sorted(configs,key=lambda x:x['id']))
        self.probes=tuple(sorted(p for p in probes if probes[p]['available']))
        self.costs=tuple(probes[p]['cost'] for p in self.probes)
        self.channels=tuple(channels[p] for p in self.probes)
        n=len(self.probes)
        self.full=(1<<n)-1
        self.all_words=(1<<(1<<n))-1
        self.one=tuple(sum(1<<w for w in range(1<<n) if w>>i&1) for i in range(n))
        cmask=sum(1<<i for i,p in enumerate(self.probes) if channels[p]=='content')
        amask=self.full^cmask
        by_id={c['id']:c for c in configs}
        masks={}
        for c in configs:
            groups=[(sum(1<<i for i,p in enumerate(self.probes) if p in g['probes']),g['max_errors']) for g in c['groups']]
            masks[c['id']]=[e for e in range(1<<n)
                if e.bit_count()<=c['total_max_errors'] and (e&cmask).bit_count()<=c['content_max_errors']
                and (e&amask).bit_count()<=c['audit_max_errors']
                and all((e&m).bit_count()<=limit for m,limit in groups)]
        words=[]
        for h,cid in self.ids:
            c=by_id[cid]
            pattern=sum((hypotheses[h][p] if channels[p]=='content' else c['audit_predictions'][p])<<i
                        for i,p in enumerate(self.probes))
            words.append(sum(1<<(pattern^e) for e in masks[cid]))
        self.words=tuple(words)
        self.compatible=lru_cache(None)(self._compatible)
        self.worst=lru_cache(None)(self._worst)
        self.guarantee=lru_cache(None)(self._guarantee)

    @staticmethod
    def label(pair,target):
        return pair if target=='pair' else pair[0 if target=='hypothesis' else 1]

    def projection(self,filt,target):
        return sorted({self.label(pair,target) for pair,w in zip(self.ids,self.compatible(filt)) if w})

    def score(self,filt):
        return len(self.projection(filt,'hypothesis')),self.count(filt)

    def _worst(self,filt,t,budget):
        best=self.score(filt)
        if best[1]<=1 or not t or len(self.equiv(filt))==1:
            return best
        for i in self.useful(filt,t):
            if self.costs[i]<=budget:
                best=min(best,self.child_worst(filt,t,budget,i))
                if best==(1,1):break
        return best

    def _guarantee(self,filt,t,target):
        n=len(self.projection(filt,target))
        if n<=1:return 0 if n else None
        # One common response word for two different target values precludes
        # guaranteed discrimination even with every remaining accessible probe.
        ws=self.compatible(filt)
        labels=[self.label(p,target) for p in self.ids]
        if any(a&b and labels[j]!=labels[k] for j,a in enumerate(ws) for k,b in enumerate(ws) if j<k):
            return None
        options=[]
        for i in self.useful(filt,t):
            costs=[self.guarantee(q,t^(1<<i),target) for q in self.branches(filt,i)]
            if all(c is not None for c in costs):
                options.append(self.costs[i]+max(costs))
        return min(options) if options else None

    def select(self,filt,t,budget,mode):
        feasible=[i for i in self.useful(filt,t) if self.costs[i]<=budget]
        if not feasible:return None
        if mode=='audit_first':
            return min(feasible,key=lambda i:(self.channels[i]!='audit',*self.greedy_key(filt,i)))
        if mode=='greedy':
            return min(feasible,key=lambda i:self.greedy_key(filt,i))
        return min(feasible,key=lambda i:(self.child_worst(filt,t,budget,i),*self.greedy_key(filt,i)))


def pair_objects(pairs):
    return [{'hypothesis':h,'configuration':c} for h,c in pairs]


def score_object(score):
    return {'hypotheses':score[0],'pairs':score[1]}


def plan(contract,contract_pin,transcript,transcript_pin,mode='optimal'):
    if mode not in MODES:raise ValueError('Invalid joint audit mode')
    probes,hypotheses,channels,configs=read_contract(contract,contract_pin)
    observations,spent=read_transcript(transcript,transcript_pin,contract_pin,probes,contract['budget'])
    eng=JointPlanner(probes,hypotheses,channels,configs)
    filt,t=eng.all_words,eng.full
    budget=contract['budget']-spent
    for p,y in observations.items():
        i=eng.probes.index(p);filt=eng.filter(filt,i,y);t^=1<<i
    pairs=eng.projection(filt,'pair')
    hs=eng.projection(filt,'hypothesis')
    cs=eng.projection(filt,'configuration')
    gs={target:eng.guarantee(filt,t,target) for target in TARGETS}
    rec=None
    if not pairs:
        status='inconsistent_under_joint_contract'
    elif len(pairs)==1:
        status='identified_pair_under_joint_contract'
    else:
        i=eng.select(filt,t,budget,mode) if len(eng.equiv(filt))>1 else None
        if i is None:
            if len(hs)==1:status='identified_hypothesis_only_under_joint_contract'
            elif len(eng.equiv(filt))==1:status='indistinguishable_under_joint_contract'
            else:status='budget_limited'
        else:
            status='request_observation'
            branches={}
            for y in (0,1):
                q=eng.filter(filt,i,y)
                ps=eng.projection(q,'pair')
                branches[str(y)]={'pairs':pair_objects(ps),'hypotheses':eng.projection(q,'hypothesis'),
                    'configurations':eng.projection(q,'configuration'),'possible_under_contract':bool(ps)}
            rec={'probe':eng.probes[i],'channel':eng.channels[i],'cost':eng.costs[i],'branches':branches,
                 'optimal_lexicographic_residual_after_request':score_object(eng.child_worst(filt,t,budget,i))}
    discrepancies=[]
    by_id={c['id']:c for c in configs}
    for h,cid in eng.ids:
        c=by_id[cid]
        content_flips={p for p,y in observations.items() if channels[p]=='content' and hypotheses[h][p]!=y}
        audit_flips={p for p,y in observations.items() if channels[p]=='audit' and c['audit_predictions'][p]!=y}
        counts={g['id']:len(content_flips.intersection(g['probes'])) for g in c['groups']}
        total=len(content_flips)+len(audit_flips)
        discrepancies.append({'hypothesis':h,'configuration':cid,'content':len(content_flips),'audit':len(audit_flips),
            'total':total,'by_content_group':counts,'violated_groups':sorted(g['id'] for g in c['groups'] if counts[g['id']]>g['max_errors']),
            'content_exceeded':len(content_flips)>c['content_max_errors'],'audit_exceeded':len(audit_flips)>c['audit_max_errors'],
            'total_exceeded':total>c['total_max_errors']})
    return {'scope':'experimental_advisory_joint_audit_planning_only','mode':mode,'status':status,
        'contract_sha256':contract_pin,'transcript_sha256':transcript_pin,
        'surviving_pairs':pair_objects(pairs),'surviving_hypotheses':hs,'surviving_configurations':cs,
        'configurations_by_hypothesis':{h:[c for hh,c in pairs if hh==h] for h in sorted(hypotheses)},
        'hypothesis_identified_conditionally':len(hs)==1,'configuration_identified_conditionally':len(cs)==1,
        'pair_identified_conditionally':len(pairs)==1,
        'discrepancies_by_pair':discrepancies,'observation_count':len(observations),
        'observations_by_channel':{k:sum(channels[p]==k for p in observations) for k in ('content','audit')},
        'spent':spent,'remaining_budget':budget,'minimum_guaranteed_identification_costs':gs,
        'guaranteed_identification_within_budget':{k:v is not None and v<=budget for k,v in gs.items()},
        'optimal_lexicographic_residual':score_object(eng.worst(filt,t,budget)),
        'accessible_pair_response_equivalence_classes':[pair_objects(g) for g in eng.equiv(filt)],
        'overlapping_response_pairs':[{'pairs':pair_objects(r['hypotheses']),'shared_response_count':r['shared_response_count']}
                                      for r in eng.overlaps(filt)],
        'remaining_accessible_probes':[p for i,p in enumerate(eng.probes) if t>>i&1],
        'recommendation':rec,'error_bounds_verified':False,'source_configuration_verified':False,
        'audit_predictions_verified':False,'observations_acquired':False,'hypothesis_truth_verified':False}
