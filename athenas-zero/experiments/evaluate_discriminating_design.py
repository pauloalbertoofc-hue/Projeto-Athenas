"""Independent E-049 oracle: ANF family, projection XOR histogram, response enumeration."""
from collections import Counter
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.discriminating_design import propose,_Portfolio
from athenas_zero.portuguese import _digest
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'discriminating_design_v1'
OUT=ROOT/'experiments'/'results'/'discriminating_design_v1.json'
def load(path):return json.loads(path.read_text(encoding='utf-8'))


class Oracle:
    def __init__(self,c,d):
        self.ids=tuple(sorted(p['id'] for p in c['points']))
        self.visible=tuple(sorted(p['id'] for p in c['points'] if p['role']!='reserved'))
        self.reserved=tuple(sorted(set(self.ids)-set(self.visible)))
        self.dids=tuple(sorted(d['discovery']['costs']))
        self.cost={**d['discovery']['costs'],**d['validation']['costs']}
        self.db=d['discovery']['budget'];self.vb=d['validation']['budget']
        self.dc=d['discovery']['max_errors'];self.vc=d['validation']['max_errors']
        self.patterns=[row['predictions'] for row in d['outside_patterns']]
        self.family={ 'h_'+_digest(dict(zip(self.ids,row))):dict(zip(self.ids,row)) for row in oracle_family(c)}
        self.known={tuple(t[p] for p in self.ids) for t in self.family.values()}
        self.k=len(self.family)
        self.projections={name:sum(t[p]*2**i for i,p in enumerate(self.visible)) for name,t in self.family.items()}
        self.hist=Counter(x^y for x in self.projections.values() for y in self.projections.values())
        self.near=lru_cache(None)(self._near)
        self.metrics=lru_cache(None)(self._metrics)

    def bits(self,pts):return sum(2**self.visible.index(p) for p in pts)

    def _near(self,mask,cap):
        return {w for w in self.hist if (w&mask).bit_count()<=2*cap}

    def schedule(self,pts,budget):
        remaining=set(pts);result=[]
        while any(self.cost[p]<=budget for p in remaining):
            p=min((p for p in remaining if self.cost[p]<=budget),key=lambda x:(self.cost[x],x))
            result.append(p);remaining.remove(p);budget-=self.cost[p]
        return tuple(result)

    def _metrics(self,ds,vs):
        dm,vm=self.bits(ds),self.bits(vs)
        nd,nv=len(ds),len(vs)
        # Enumerate the projected Boolean differences, not the production binomial formula.
        # Factor per phase; unscheduled coordinates are unrestricted.
        dwords=sum(sum(w)<=2*self.dc for w in product((0,1),repeat=nd))
        vwords=sum(sum(w)<=2*self.vc for w in product((0,1),repeat=nv))
        volume=dwords*vwords*2**(len(self.ids)-nd-nv)
        near=self.near(dm,self.dc)&self.near(vm,self.vc)
        external=self.k*volume-sum(self.hist[w] for w in near)
        pure=[];guarded=[]
        if volume<=self.k:
            for name,t in sorted(self.family.items()):
                x=self.projections[name]
                n=sum((x^y) in near for y in self.projections.values())
                if n!=volume:continue
                pure.append(name)
                if not any(sum(t[p]!=pat[p] for p in ds if pat[p] is not None)<=2*self.dc and
                           sum(t[p]!=pat[p] for p in vs if pat[p] is not None)<=2*self.vc for pat in self.patterns):guarded.append(name)
        return external,volume,pure,guarded

    def row(self,dids):
        dids=tuple(dids);vids=tuple(p for p in self.visible if p not in dids)
        ds=self.schedule(dids,self.db);vs=self.schedule(vids,self.vb)
        ext,volume,pure,guarded=self.metrics(ds,vs)
        cd=sum(self.cost[p] for p in ds);cv=sum(self.cost[p] for p in vs)
        return {'discovery_point_ids':list(dids),'validation_point_ids':list(vids),'discovery_schedule':list(ds),
                'validation_schedule':list(vs),'discovery_cost':cd,'validation_cost':cv,'total_cost':cd+cv,
                'confusion_ball_table_count_per_internal':volume,'confusable_internal_external_pairs':ext,
                'class_pure_robust_candidate_count':len(pure),'guarded_robust_candidate_count':len(guarded),
                'class_pure_candidate_ids':pure,'guarded_robust_candidate_ids':guarded,
                'universal_class_discrimination_possible':ext==0,'universal_guarded_discrimination_possible':len(guarded)==self.k}

    def check_responses(self,row):
        """For chosen schedules directly enumerate possible projected response pairs and completions."""
        ds,vs=tuple(row['discovery_schedule']),tuple(row['validation_schedule'])
        points=ds+vs;nd=len(ds);n=len(points)
        groups={}
        for name,t in self.family.items():
            word=sum(t[p]*2**i for i,p in enumerate(points))
            groups.setdefault(word,set()).add(name)
        fullness=2**(len(self.ids)-n)
        dm=2**nd-1;vm=(2**n-1)^dm
        dcap=self.dc;vcap=self.vc
        # First enumerate joint projected truths. All projected words have fullness completions.
        outsiders={w:fullness-len(groups.get(w,())) for w in range(2**n)}
        direct_pairs=0
        for x,names in groups.items():
            direct_pairs+=len(names)*sum(count for y,count in outsiders.items()
                if ((x^y)&dm).bit_count()<=2*dcap and ((x^y)&vm).bit_count()<=2*vcap)
        assert direct_pairs==row['confusable_internal_external_pairs']
        # Response y admits an outside completion exactly when a nonempty external
        # projection group is in its independent Hamming balls.
        bad=set();guard_bad=set();responses=0
        for y in range(2**n):
            compatible={name for word,names in groups.items() if ((word^y)&dm).bit_count()<=dcap and
                        ((word^y)&vm).bit_count()<=vcap for name in names}
            if not compatible:continue
            responses+=1
            if any(count and ((word^y)&dm).bit_count()<=dcap and ((word^y)&vm).bit_count()<=vcap for word,count in outsiders.items()):
                bad.update(compatible)
            answer={p:(y>>i)&1 for i,p in enumerate(points)}
            if any(sum(pat[p] is not None and pat[p]!=answer[p] for p in ds)<=dcap and
                   sum(pat[p] is not None and pat[p]!=answer[p] for p in vs)<=vcap for pat in self.patterns):
                guard_bad.update(compatible)
        assert sorted(self.family.keys()-bad)==row['class_pure_candidate_ids']
        assert sorted(self.family.keys()-(bad|guard_bad))==row['guarded_robust_candidate_ids']
        witness=row['mixed_witness']
        assert (witness is None)==(direct_pairs==0)
        if witness:
            assert witness['internal_table']==self.family[witness['internal_candidate_id']]
            assert tuple(witness['external_table'][p] for p in self.ids) not in self.known
            for phase,schedule,cap in [('discovery',ds,dcap),('validation',vs,vcap)]:
                resp=witness['hypothetical_'+phase+'_responses'];assert set(resp)==set(schedule)
                for table in ('internal_table','external_table'):
                    assert sum(witness[table][p]!=y for p,y in resp.items())<=cap
        return responses

    def close(self):self.near.cache_clear();self.metrics.cache_clear()


def score(r):return (-r['guarded_robust_candidate_count'],r['confusable_internal_external_pairs'])
def key(r):return (*score(r),r['total_cost'],tuple(r['discovery_point_ids']))


def evaluate(split):
    rows=[]
    for case in load(DATA/f'cases_{split}.json'):
        c=case['contract'];cp=_digest(c);d={**case['design_fields'],'contract_sha256':cp};dp=_digest(d)
        r=propose(c,cp,d,dp)
        o=Oracle(c,d);p=_Portfolio(c,cp,d,dp)
        try:
            fixed=o.row(o.dids);best=fixed;counts=[0,0,0];assignments=0
            for dis in combinations(o.visible,len(o.dids)):
                expected=o.row(dis);actual=p.row(dis);assert actual==expected,(case['id'],dis)
                assignments+=1
                counts[0 if score(expected)<score(fixed) else 1 if score(expected)==score(fixed) else 2]+=1
                if key(expected)<key(best):best=expected
            for name,expected in [('baseline',fixed),('recommended',best)]:
                assert {k:v for k,v in r[name].items() if k!='mixed_witness'}==expected
                output=r['baseline_fixed_template' if name=='baseline' else 'recommended_new_template']
                cc,dd=output['contract'],output['design']
                assert output['contract_sha256']==_digest(cc) and output['design_sha256']==_digest(dd)
                assert dd['contract_sha256']==_digest(cc)
                assert {p['id'] for p in cc['points'] if p['role']=='reserved'}==set(o.reserved)
                assert {p['id'] for p in cc['points'] if p['role']=='discovery'}==set(expected['discovery_point_ids'])
                assert {p['id'] for p in cc['points'] if p['role']=='validation'}==set(expected['validation_point_ids'])
                assert {**dd['discovery']['costs'],**dd['validation']['costs']}==o.cost
                assert dd['outside_patterns']==d['outside_patterns']
                assert all(dd[role]['strategy']=='fixed' and dd[role]['budget']==d[role]['budget'] and
                           dd[role]['max_errors']==d[role]['max_errors'] for role in ('discovery','validation'))
                assert cc['bases']==c['bases'] and cc['features']==c['features']
                assert [{k:v for k,v in p.items() if k!='role'} for p in cc['points']]==[{k:v for k,v in p.items() if k!='role'} for p in c['points']]
            assert assignments==r['assignments_evaluated']
            assert counts==[r['assignments_scientifically_'+k+'_to_baseline' if k=='equal' else 'assignments_scientifically_'+k+'_than_baseline'] for k in ('better','equal','worse')]
            groups=Counter(o.projections.values());full=2**len(o.reserved)
            assert r['irreducible_same_observable_pairs']==sum(k*(full-k) for k in groups.values())
            assert r['irreducibly_ambiguous_candidate_count']==sum(k for k in groups.values() if k<full)
            checked=o.check_responses(r['baseline'])+o.check_responses(r['recommended'])
            assert not any(r[f] for f in ('discovery_outcomes_used','validation_outcomes_used','reserved_outcomes_used',
                                          'observations_acquired','experiment_activated','scientific_acceptance','new_hypothesis_promoted'))
            rows.append({'case':case['id'],'size':case['size'],'compatible_response_words_checked':checked,'diagnostic':r})
        finally:o.close();p.close()
    summary={}
    for size in ('all',2,3,4):
        selected=[row for row in rows if size=='all' or row['size']==size];rr=[x['diagnostic'] for x in selected]
        def sums(field,phase):return sum(r[phase][field] for r in rr)
        summary[str(size)]={'contracts':len(rr),'assignments_verified':sum(r['assignments_evaluated'] for r in rr),
             'compatible_response_words_checked':sum(x['compatible_response_words_checked'] for x in selected),
             'status_counts':{s:sum(r['status']==s for r in rr) for s in ('scientific_objective_improved','cost_reduced_only','no_scientific_or_cost_improvement')},
             'confusable_pairs_baseline':sums('confusable_internal_external_pairs','baseline'),
             'confusable_pairs_recommended':sums('confusable_internal_external_pairs','recommended'),
             'confusable_pairs_lower':sum(r['recommended']['confusable_internal_external_pairs']<r['baseline']['confusable_internal_external_pairs'] for r in rr),
             'guarded_candidates_baseline':sums('guarded_robust_candidate_count','baseline'),
             'guarded_candidates_recommended':sums('guarded_robust_candidate_count','recommended'),
             'guarded_candidates_increased':sum(r['recommended']['guarded_robust_candidate_count']>r['baseline']['guarded_robust_candidate_count'] for r in rr),
             'family_candidates':sum(r['grammar_candidate_count'] for r in rr),
             'cost_baseline':sums('total_cost','baseline'),'cost_recommended':sums('total_cost','recommended'),
             'universal_class_possible_baseline':sums('universal_class_discrimination_possible','baseline'),
             'universal_class_possible_recommended':sums('universal_class_discrimination_possible','recommended'),
             'irreducible_pairs':sum(r['irreducible_same_observable_pairs'] for r in rr),
             'irreducibly_ambiguous_candidates':sum(r['irreducibly_ambiguous_candidate_count'] for r in rr)}
    return {'summary':summary,'diagnostics':rows}

if __name__=='__main__':
    report={'experiment':'E-049','calibration':evaluate('calibration'),'test':evaluate('test'),
            'discovery_outcomes_used':False,'validation_outcomes_used':False,'reserved_outcomes_used':False,'reference_truth_used':False}
    OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    print(json.dumps({s:report[s]['summary'] for s in ('calibration','test')},indent=2))
