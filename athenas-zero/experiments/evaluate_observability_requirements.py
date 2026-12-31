"""Independent E-050 oracle: projection fibers, brute role assignments and Hamming."""
from collections import Counter
from itertools import product,combinations
from pathlib import Path
import json
from athenas_zero.observability_requirements import assess
from athenas_zero.portuguese import _digest
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'observability_requirements_v1'
OUT=ROOT/'experiments'/'results'/'observability_requirements_v1.json'
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def key(row):return row['total_cost'],tuple(row['discovery_point_ids']),tuple(row['validation_point_ids'])

def oracle(c,d,p,r):
    ids=tuple(sorted(point['id'] for point in c['points']));n=len(ids)
    fam=oracle_family(c);tables=[dict(zip(ids,w)) for w in fam]
    # Each single-coordinate projection has exactly two completions.
    essential=[]
    for j,point in enumerate(ids):
        fibers=Counter(w[:j]+w[j+1:] for w in fam)
        if any(count==1 for count in fibers.values()):essential.append(point)
    free=sorted(set(ids)-set(essential))
    assert essential==r['essential_point_ids'] and free==r['nonessential_point_ids']
    assert r['minimum_logical_observation_count']==len(essential)
    assert r['minimum_mandatory_essential_cost']==sum(p['point_costs'][x] for x in essential)
    assert set(r['essential_coordinate_witnesses'])==set(essential)
    for point,w in r['essential_coordinate_witnesses'].items():
        a,b=w['internal_table'],w['external_table']
        assert tuple(a[x] for x in ids) in fam and tuple(b[x] for x in ids) not in fam
        assert [x for x in ids if a[x]!=b[x]]==[point]
        assert w['internal_candidate_id']=='h_'+_digest(a)
    patterns={row['id']:row['predictions'] for row in d['outside_patterns']}
    shadows={name for name,pat in patterns.items() if any(all(y is None or t[x]==y for x,y in pat.items()) for t in tables)}
    assert r['guard_shadow_pattern_ids']==sorted(shadows)
    assert set(r['guard_shadow_witnesses'])==shadows
    for name,w in r['guard_shadow_witnesses'].items():
        assert tuple(w['internal_table'][x] for x in ids) in fam
        assert w['internal_candidate_id']=='h_'+_digest(w['internal_table'])
        assert w['pattern_known_coordinates']=={x:y for x,y in patterns[name].items() if y is not None}
        assert all(w['internal_table'][x]==y for x,y in w['pattern_known_coordinates'].items())
    minimum=p['minimum_reserved_points'];costs=p['point_costs']
    dc,vc=d['discovery']['max_errors'],d['validation']['max_errors'];db,vb=d['discovery']['budget'],d['validation']['budget']
    maxreserve=min(n-2,len(free));clean=8*((dc==0)+(vc==0))
    reserve_ok=minimum<=maxreserve
    assert r['maximum_structural_reserve_points']==maxreserve and r['reserve_constraint_possible']==reserve_ok
    assert r['clean_phase_capacity']==clean
    assert r['grammar_candidate_count']==len(fam)
    assert r['essential_points_in_source_reserve']==sorted(x['id'] for x in c['points'] if x['role']=='reserved' and x['id'] in essential)
    class_best=class_fit=guard_best=guard_fit=None;examined=0;minimal=0;minimal_fit=0
    excluded=not reserve_ok or len(essential)>clean
    # Fibers give a necessary reserve/capacity exclusion before enumeration.
    if not excluded:
        outsiders=[w for w in product((0,1),repeat=n) if w not in fam] if n<=8 else None
        ix={x:i for i,x in enumerate(ids)}
        if n<=8:
            assignments=(tuple(tuple(x for x,role in zip(ids,roles) if role==i) for i in range(3))
                         for roles in product(range(3),repeat=n))
        else:
            # Independent subset enumeration of essential allocations; any
            # optimum uses only a filler for an empty phase.
            def reduced():
                E=set(essential);F=set(free)
                for j in range(len(E)+1):
                    for d0 in combinations(essential,j):
                        v0=tuple(sorted(E-set(d0)))
                        if (d0 and dc) or (v0 and vc):continue
                        for a,b in product([None] if d0 else free,[None] if v0 else free):
                            dd=set(d0)|({a} if a is not None else set());vv=set(v0)|({b} if b is not None else set())
                            if dd&vv:continue
                            yield tuple(sorted(dd)),tuple(sorted(vv)),tuple(sorted((F|E)-dd-vv))
            assignments=reduced()
        for ds,vs,rs in assignments:
            if not 1<=len(ds)<=8 or not 1<=len(vs)<=8 or len(rs)<minimum:continue
            examined+=1
            di=tuple(ix[x] for x in ds);vi=tuple(ix[x] for x in vs)
            if outsiders is not None:
                pure=not any(sum(a[i]!=b[i] for i in di)<=2*dc and sum(a[i]!=b[i] for i in vi)<=2*vc for a in fam for b in outsiders)
            else:
                # Independent fiber purity of the union of clean coordinates.
                seen=tuple(ix[x] for x in ((ds if dc==0 else ())+(vs if vc==0 else ())))
                groups=Counter(tuple(w[i] for i in seen) for w in fam)
                pure=all(k==2**(n-len(seen)) for k in groups.values())
            if not pure:continue
            guard=not any(sum(t[x]!=pat[x] for x in ds if pat.get(x) is not None)<=2*dc and
                          sum(t[x]!=pat[x] for x in vs if pat.get(x) is not None)<=2*vc
                          for t in tables for pat in patterns.values())
            cd=sum(costs[x] for x in ds);cv=sum(costs[x] for x in vs);fit=cd<=db and cv<=vb
            row={'discovery_point_ids':list(ds),'validation_point_ids':list(vs),'reserved_point_ids':list(rs),
                 'discovery_cost':cd,'validation_cost':cv,'total_cost':cd+cv}
            e=set(essential);f=set(free)
            if all(len(set(s)&f)==(0 if set(s)&e else 1) for s in (ds,vs)):
                minimal+=1;minimal_fit+=fit
            if class_best is None or key(row)<key(class_best):class_best=row
            if fit and (class_fit is None or key(row)<key(class_fit)):class_fit=row
            if guard and (guard_best is None or key(row)<key(guard_best)):guard_best=row
            if guard and fit and (guard_fit is None or key(row)<key(guard_fit)):guard_fit=row
    expect={'minimum_class_schedule_without_budget':class_best,'minimum_class_schedule_within_budget':class_fit,
            'minimum_guarded_schedule_without_budget':guard_best,'minimum_guarded_schedule_within_budget':guard_fit,
            'minimal_class_schedules_evaluated':minimal,'minimal_class_schedules_within_budget':minimal_fit}
    for k,v in expect.items():assert r[k]==v,(k,r[k],v)
    status=('reserve_constraint_impossible' if not reserve_ok else 'error_or_phase_capacity_impossible' if class_best is None else
            'additional_budget_required' if class_fit is None else 'class_possible_guard_blocked' if guard_fit is None else 'guarded_universal_possible')
    assert status==r['status']
    assert r['universal_class_discrimination_within_budget']==(class_fit is not None)
    assert r['universal_guarded_discrimination_within_budget']==(guard_fit is not None)
    template=r['affordable_class_template_for_fresh_experiment'];assert (template is not None)==(class_fit is not None)
    if template:
        cc,dd=template['contract'],template['design']
        assert template['contract_sha256']==_digest(cc) and template['design_sha256']==_digest(dd)
        assert dd['contract_sha256']==_digest(cc)
        assert all(cc[k]==c[k] for k in ('bases','features','max_terms','max_degree'))
        assert [{k:v for k,v in x.items() if k!='role'} for x in cc['points']]==[{k:v for k,v in x.items() if k!='role'} for x in c['points']]
        for role in ('discovery','validation','reserved'):
            assert sorted(x['id'] for x in cc['points'] if x['role']==role)==class_fit[role+'_point_ids']
        for role in ('discovery','validation'):
            assert dd[role]['strategy']=='fixed'
            assert dd[role]['budget']==d[role]['budget'] and dd[role]['max_errors']==d[role]['max_errors']
            assert dd[role]['costs']=={x:costs[x] for x in class_fit[role+'_point_ids']}
        observable=class_fit['discovery_point_ids']+class_fit['validation_point_ids']
        assert {x['id']:x['predictions'] for x in dd['outside_patterns']}=={name:{x:pat.get(x) for x in observable} for name,pat in patterns.items()}
    for f in ('source_contract_modified','source_experiment_reopened','experiment_activated','operational_policy_changed',
              'scientific_acceptance','conditional_membership_accepted_by_rule','observations_acquired','discovery_outcomes_used',
              'validation_outcomes_used','reserved_outcomes_used','new_hypothesis_promoted'):
        assert not r[f]
    return examined,excluded


def evaluate(split):
    rows=[]
    for case in load(DATA/f'cases_{split}.json'):
        c,d,p=[case[k] for k in ('contract','design','policy')]
        r=assess(c,_digest(c),d,_digest(d),p,_digest(p))
        checked,excluded=oracle(c,d,p,r)
        rows.append({'case':case['id'],'group':case['group'],'probe_kind':case.get('probe_kind'),
                     'size':case['size'],'oracle_assignments_checked':checked,'oracle_analytical_exclusion':excluded,'diagnostic':r})
    summary={}
    statuses=('reserve_constraint_impossible','error_or_phase_capacity_impossible','additional_budget_required','class_possible_guard_blocked','guarded_universal_possible')
    for group in ('all','native','probe'):
        selected=[x for x in rows if group=='all' or x['group']==group];rr=[x['diagnostic'] for x in selected]
        summary[group]={'contracts':len(rr),'statuses':{s:sum(r['status']==s for r in rr) for s in statuses},
                        'essential_coordinates':sum(len(r['essential_point_ids']) for r in rr),
                        'total_coordinates':sum(len(r['point_costs']) for r in rr),
                        'essential_witnesses_verified':sum(len(r['essential_coordinate_witnesses']) for r in rr),
                        'guard_shadow_contracts':sum(bool(r['guard_shadow_pattern_ids']) for r in rr),
                        'class_schedules_without_budget':sum(r['minimum_class_schedule_without_budget'] is not None for r in rr),
                        'class_schedules_within_budget':sum(r['minimum_class_schedule_within_budget'] is not None for r in rr),
                        'guarded_schedules_within_budget':sum(r['minimum_guarded_schedule_within_budget'] is not None for r in rr),
                        'source_reserve_has_essential':sum(bool(r['essential_points_in_source_reserve']) for r in rr),
                        'oracle_analytical_exclusions':sum(x['oracle_analytical_exclusion'] for x in selected),
                        'oracle_assignments_checked':sum(x['oracle_assignments_checked'] for x in selected),
                        'minimal_schedules_checked':sum(r['minimal_class_schedules_evaluated'] for r in rr)}
    return {'summary':summary,'diagnostics':rows}

if __name__=='__main__':
    report={'experiment':'E-050','calibration':evaluate('calibration'),'test':evaluate('test'),
            'discovery_outcomes_used':False,'validation_outcomes_used':False,'reserved_outcomes_used':False,'reference_truth_used':False}
    OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    print(json.dumps({s:report[s]['summary'] for s in ('calibration','test')},indent=2))
