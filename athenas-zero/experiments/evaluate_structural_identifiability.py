"""Independent E-048 oracle: enumerate complete V response extensions; no production masks."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan
from athenas_zero.structural_identifiability import assess
from athenas_zero.portuguese import _digest
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'structural_identifiability_v1'
OUT=ROOT/'experiments'/'results'/'structural_identifiability_v1.json'

def load(path):return json.loads(path.read_text(encoding='utf-8'))
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))

class Oracle:
    """Project unions of complete response words; adaptive tree over extensions."""
    def __init__(self,c,d,dt,family,proposal):
        self.ids=tuple(sorted(p['id'] for p in c['points']))
        self.v=tuple(sorted(d['validation']['costs']))
        self.cost=d['validation']['costs'];self.budget=d['validation']['budget']
        self.cap=d['validation']['max_errors'];self.dcap=d['discovery']['max_errors']
        self.dobs={o['point']:o['observed'] for o in dt['observations']}
        self.known={tuple(row['predictions'][p] for p in self.ids):row['id'] for row in proposal['candidates']}
        self.patterns={row['id']:row['predictions'] for row in d['outside_patterns'] if
                       sum(row['predictions'][p] is not None and row['predictions'][p]!=y for p,y in self.dobs.items())<=self.dcap}
        self.admitted=set()
        groups={}
        for row in product((0,1),repeat=len(self.ids)):
            table=dict(zip(self.ids,row))
            if sum(table[p]!=y for p,y in self.dobs.items())>self.dcap:continue
            self.admitted.add(row)
            word=tuple(table[p] for p in self.v)
            k,o=groups.setdefault(word,(set(),False))
            if row in family:k.add(self.known[row])
            else:groups[word]=(k,True)
        assert set(self.known)==(family & self.admitted)
        self.words=tuple(product((0,1),repeat=len(self.v)))
        self.full={}
        for resp in self.words:
            ks=set();outside=False
            for word,(k,o) in groups.items():
                if sum(x!=y for x,y in zip(word,resp))<=self.cap:ks.update(k);outside|=o
            external={name for name,t in self.patterns.items() if
                      sum(t[p] is not None and t[p]!=y for p,y in zip(self.v,resp))<=self.cap}
            self.full[resp]=(ks,outside,external)
        self.projection=lru_cache(None)(self._projection)
        self.decision=lru_cache(None)(self._decision)

    def _projection(self,obs):
        k=set();o=False;e=set()
        for word,(ks,oo,ex) in self.full.items():
            if all(word[i]==y for i,y in obs):
                k.update(ks);o|=oo;e.update(ex)
        return k,o,e

    def _decision(self,obs,guard):
        k,o,e=self.projection(obs)
        if not k or (not o and (not guard or not e)):return 0
        unused=set(range(len(self.v)))-{i for i,_ in obs};values=[]
        for i in unused:
            children=[self.decision(tuple(sorted(obs+((i,y),))),guard) for y in (0,1)]
            if None not in children:values.append(self.cost[self.v[i]]+max(children))
        return min(values,default=None)

    def observations(self,obs):
        return {self.v[i]:y for i,y in obs}

    def check(self,r):
        minimum_positive=minimum_pure=minimum_guard=None
        certs=dict.fromkeys(self.known.values());some=set()
        counts=dict.fromkeys(('infeasible','external_only','mixed','internal_only_guard_blocked','guarded_positive'),0)
        full_mixed=full_block=None
        subsets=[s for n in range(len(self.v)+1) for s in combinations(range(len(self.v)),n)]
        subsets.sort(key=lambda s:(sum(self.cost[self.v[i]] for i in s),len(s),tuple(self.v[i] for i in s)))
        affordable=states=0
        for subset in subsets:
            points=[self.v[i] for i in subset];cost=sum(self.cost[p] for p in points);affordable+=cost<=self.budget
            pure=guard=True;bad=set()
            # Production enumerates numeric response words with V point 0 least significant.
            words=sorted(product((0,1),repeat=len(subset)),key=lambda w:tuple(reversed(w)))
            for y in words:
                obs=tuple(zip(subset,y));k,o,e=self.projection(obs);states+=1
                if not(k or o):category='infeasible'
                elif not k:category='external_only'
                elif o:category='mixed';pure=guard=False;bad.update(k)
                elif e:category='internal_only_guard_blocked';guard=False;bad.update(k)
                else:
                    category='guarded_positive';some.update(k)
                    if minimum_positive is None:minimum_positive={'cost':cost,'points':points,'hypothetical_responses':self.observations(obs)}
                if len(subset)==len(self.v):
                    counts[category]+=1
                    if category=='mixed' and full_mixed is None:full_mixed=obs
                    if category=='internal_only_guard_blocked' and full_block is None:full_block=obs
            if pure and minimum_pure is None:minimum_pure={'cost':cost,'points':points}
            if guard and minimum_guard is None:minimum_guard={'cost':cost,'points':points}
            for name in certs.keys()-bad:
                if certs[name] is None:certs[name]={'cost':cost,'points':points}
        ac=self.decision((),False);ag=self.decision((),True)
        status=('no_internal_candidate' if not certs else 'structurally_unattainable' if minimum_positive is None else
                'additional_budget_required' if minimum_positive['cost']>self.budget else 'positive_possible_within_budget')
        expected={'status':status,'subsets_evaluated':len(subsets),'affordable_subsets':affordable,
                  'hypothetical_states_evaluated':states,'full_validation_response_counts':counts,
                  'internal_after_discovery':len(certs),'external_after_discovery':len(self.admitted)-len(certs),
                  'minimum_possible_guarded_positive':minimum_positive,'minimum_fixed_class_discrimination':minimum_pure,
                  'minimum_adaptive_class_discrimination_cost':ac,'minimum_fixed_guarded_discrimination':minimum_guard,
                  'minimum_adaptive_guarded_discrimination_cost':ag,
                  'class_discrimination_within_budget':ac is not None and ac<=self.budget,
                  'guarded_discrimination_within_budget':ag is not None and ag<=self.budget,
                  'candidates_with_some_positive_response':len(some),'candidate_fixed_robust_certificates':certs,
                  'candidates_robustly_certifiable_fixed':sum(x is not None for x in certs.values()),
                  'candidates_robustly_certifiable_within_budget':sum(x is not None and x['cost']<=self.budget for x in certs.values())}
        for f,v in expected.items():assert r[f]==v,(f,r[f],v)
        for field,obs in (('full_validation_mixed_witness',full_mixed),('full_validation_guard_block_witness',full_block)):
            witness=r[field]
            assert (witness is None)==(obs is None)
            if witness is None:continue
            assert witness['hypothetical_responses']==self.observations(obs)
            for name in ('internal_table','external_table'):
                if name not in witness:continue
                row=tuple(witness[name][p] for p in self.ids)
                assert row in self.admitted and (row in self.known)==(name=='internal_table')
                assert sum(witness[name][p]!=y for p,y in witness['hypothetical_responses'].items())<=self.cap
            if 'surviving_external_pattern_ids' in witness:
                assert witness['surviving_external_pattern_ids']==sorted(self.projection(obs)[2])
        assert not any(r[f] for f in ('scientific_acceptance','conditional_membership_accepted_by_rule','validation_outcomes_used',
                                      'reserved_outcomes_used','observations_acquired','hypothesis_truth_verified','new_hypothesis_promoted'))
        self.projection.cache_clear();self.decision.cache_clear()


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json')
    rows=[]
    for case in cases:
        c=case['contract'];d={**case['design_fields'],'contract_sha256':_digest(c)}
        observed_d={p:y for p,y in outcomes[case['id']].items() if p in d['discovery']['costs']}
        family=oracle_family(c)
        for flip in range(1 if case['size']==2 else 2):
            dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
            while True:
                prior=run(plan,c,d,dt)
                if prior['next_observation'] is None:break
                p=prior['next_observation']['point']
                dt['observations'].append({'point':p,'observed':observed_d[p]^int(flip and not dt['observations'])})
            prop=prior['proposal'];r=run(assess,c,d,dt,prop)
            oracle=Oracle(c,d,dt,family,prop);oracle.check(r)
            rows.append({'case':case['id'],'size':case['size'],'discovery_first_inversion':bool(flip),
                         'discovery_transcript':dt,'diagnostic':r})
    groups={}
    for size in ('all',2,3,4):
        rr=[row['diagnostic'] for row in rows if size=='all' or row['size']==size]
        groups[str(size)]={'diagnostics':len(rr),
            'statuses':{k:sum(r['status']==k for r in rr) for k in ('no_internal_candidate','structurally_unattainable','additional_budget_required','positive_possible_within_budget')},
            'full_partition_mixed_witnesses':sum(r['full_validation_mixed_witness'] is not None for r in rr),
            'full_partition_guard_blocks':sum(r['full_validation_guard_block_witness'] is not None for r in rr),
            'uniform_class_discrimination_possible':sum(r['minimum_adaptive_class_discrimination_cost'] is not None for r in rr),
            'uniform_guarded_discrimination_possible':sum(r['minimum_adaptive_guarded_discrimination_cost'] is not None for r in rr),
            'candidate_instances':sum(r['internal_after_discovery'] for r in rr),
            'candidate_instances_certifiable_fixed':sum(r['candidates_robustly_certifiable_fixed'] for r in rr),
            'candidate_instances_certifiable_within_budget':sum(r['candidates_robustly_certifiable_within_budget'] for r in rr),
            'states_verified':sum(r['hypothetical_states_evaluated'] for r in rr)}
    return {'worlds':len(cases),'summary':groups,'diagnostics':rows}

if __name__=='__main__':
    report={'experiment':'E-048','calibration':evaluate('calibration'),'test':evaluate('test'),
            'validation_outcomes_used':False,'reserved_outcomes_used':False,'reference_truth_used':False}
    OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    print(json.dumps({s:report[s]['summary'] for s in ('calibration','test')},indent=2))
