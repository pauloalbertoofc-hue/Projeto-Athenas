"""E-054: prospective, conditional audit of source/phase error bounds."""
from __future__ import annotations

from copy import deepcopy
from .induction import read_contract
from .portuguese import _digest
from .provenance import valid_id,valid_sha

PHASES=('discovery','validation')
VIEWS=('primary_points_only','replicated_points','replicated_with_controls')


def read_design(contract,contract_pin,design,design_pin):
    _,points,_=read_contract(contract,contract_pin)
    if (not valid_sha(design_pin) or not isinstance(design,dict)
            or set(design)!={'schema','kind','contract_sha256','primary_source','sources','controls','schedule','budget'}
            or type(design['schema']) is not int or design['schema']!=1
            or design['kind']!='replicated_evidence_audit_design' or design['contract_sha256']!=contract_pin
            or type(design['budget']) is not int or not 1<=design['budget']<=480
            or not isinstance(design['sources'],list) or not 2<=len(design['sources'])<=4
            or not isinstance(design['controls'],list) or not 4<=len(design['controls'])<=8
            or not isinstance(design['schedule'],list) or not 1<=len(design['schedule'])<=96
            or _digest(design)!=design_pin):
        raise ValueError('Invalid or unbound E-054 prospective design')
    sources={}
    for row in design['sources']:
        if (not isinstance(row,dict) or set(row)!={'id','max_errors'} or not valid_id(row['id']) or row['id'] in sources
                or not isinstance(row['max_errors'],dict) or set(row['max_errors'])!=set(PHASES)
                or any(type(x) is not int or not 0<=x<=2 for x in row['max_errors'].values())):
            raise ValueError('Invalid E-054 source/phase caps')
        sources[row['id']]=row['max_errors']
    if not valid_id(design['primary_source']) or design['primary_source'] not in sources:
        raise ValueError('Invalid primary source')
    controls={}
    for row in design['controls']:
        if (not isinstance(row,dict) or set(row)!={'id','phase','expected'} or not valid_id(row['id'])
                or row['id'] in controls or row['id'] in points or row['phase'] not in PHASES
                or type(row['expected']) is not int or row['expected'] not in (0,1)):
            raise ValueError('Invalid or overlapping E-054 control')
        controls[row['id']]=row
    for phase in PHASES:
        rows=[x for x in controls.values() if x['phase']==phase]
        if not 2<=len(rows)<=4 or {r['expected'] for r in rows}!={0,1}:
            raise ValueError('Each phase needs both reference polarities')
    observable={p:r['role'] for p,r in points.items() if r['role'] in PHASES}
    expected={(s,'point',p) for s in sources for p in observable}
    expected|={(s,'control',p) for s in sources for p in controls}
    seen=set();ids=set();cost=0;phase_index=0
    for r in design['schedule']:
        if (not isinstance(r,dict) or set(r)!={'id','source','phase','kind','target','cost'}
                or not valid_id(r['id']) or r['id'] in ids or not valid_id(r['source']) or r['source'] not in sources
                or not valid_id(r['target']) or r['kind'] not in ('point','control') or r['phase'] not in PHASES
                or type(r['cost']) is not int or not 1<=r['cost']<=5):
            raise ValueError('Invalid E-054 schedule entry')
        key=(r['source'],r['kind'],r['target'])
        target_phase=observable.get(r['target']) if r['kind']=='point' else controls.get(r['target'],{}).get('phase')
        if key not in expected or key in seen or target_phase!=r['phase'] or PHASES.index(r['phase'])<phase_index:
            raise ValueError('Invalid, repeated, cross-phase or reserved E-054 measurement')
        phase_index=PHASES.index(r['phase']);seen.add(key);ids.add(r['id']);cost+=r['cost']
    if seen!=expected or cost>design['budget']:
        raise ValueError('E-054 requires full prospectively affordable source replication matrix')
    return observable,sources,controls,len(points)-len(observable)


def _read_transcript(transcript,pin,design,design_pin):
    if (not valid_sha(pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','design_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1 or transcript['design_sha256']!=design_pin
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(design['schedule'])
            or _digest(transcript)!=pin):
        raise ValueError('Invalid or unbound E-054 transcript')
    rows=[]
    for o,r in zip(transcript['observations'],design['schedule']):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=r['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):
            raise ValueError('E-054 transcript is not the committed schedule prefix')
        rows.append({**r,'observed':o['observed']})
    return rows


def _view(rows,ids,sources,controls,reserved_count):
    # Each source observes each point once; its mismatches are exact Hamming
    # discrepancies plus discrepancies against the predeclared controls.
    lanes=sorted((phase,s) for phase in PHASES for s in sources)
    pos={p:i for i,p in enumerate(ids)}
    groups={lane:{'point_mask':0,'values':0,'control_errors':0,'count':0} for lane in lanes}
    for row in rows:
        g=groups[row['phase'],row['source']];g['count']+=1
        if row['kind']=='point':
            bit=1<<pos[row['target']];g['point_mask']|=bit
            if row['observed']:g['values']|=bit
        else:g['control_errors']+=int(row['observed']!=controls[row['target']]['expected'])
    caps={lane:sources[lane[1]][lane[0]] for lane in lanes}
    active=[lane for lane in lanes if groups[lane]['count']]
    N=1<<len(ids);all_mask=(1<<N)-1
    raw={lane:bytearray((N+7)//8) for lane in active}
    errors={lane:[] for lane in active}
    minimum_total=None;minimum_excess=None;best=None;pooled_phase_min={p:None for p in PHASES}
    for w in range(N):
        ds={lane:((w^groups[lane]['values'])&groups[lane]['point_mask']).bit_count()+groups[lane]['control_errors'] for lane in active}
        total=sum(ds.values());excess=sum(max(0,v-caps[lane]) for lane,v in ds.items())
        if minimum_total is None or total<minimum_total:minimum_total=total
        key=(excess,total,w)
        if best is None or key<best:best=key;minimum_excess=excess
        for phase in PHASES:
            v=sum(ds[lane] for lane in active if lane[0]==phase)
            if pooled_phase_min[phase] is None or v<pooled_phase_min[phase]:pooled_phase_min[phase]=v
        for lane,v in ds.items():
            errors[lane].append(v)
            if v<=caps[lane]:raw[lane][w//8]|=1<<(w%8)
    masks={lane:int.from_bytes(raw[lane],'little') if lane in raw else all_mask for lane in lanes}
    def intersect(xs):
        mask=all_mask
        for lane in xs:mask&=masks[lane]
        return mask
    compatible=intersect(lanes)
    if bool(compatible)!=(minimum_excess==0):raise ValueError('E-054 incompatible relaxation audit')
    core=[]
    if not compatible:
        core=list(active)
        for lane in tuple(core):
            remaining=[x for x in core if x!=lane]
            if not intersect(remaining):core=remaining
        if not core or intersect(core) or any(not intersect([x for x in core if x!=lane]) for lane in core):
            raise ValueError('E-054 conflict core is not deletion-minimal')
    details=[];w=best[2]
    def lane_ref(lane):return {'phase':lane[0],'source':lane[1]}
    for lane in lanes:
        g=groups[lane];allowed=intersect(x for x in lanes if x!=lane)
        vals=errors.get(lane)
        if vals is None:
            min_conditional=0 if allowed else None;minimum=0;best_errors=0
        else:
            minimum=min(vals);best_errors=vals[w]
            # Only when all other source/phase bounds can coexist.
            min_conditional=None
            while allowed:
                bit=allowed&-allowed;j=bit.bit_length()-1;allowed^=bit
                v=vals[j]
                if min_conditional is None or v<min_conditional:min_conditional=v
                if min_conditional==minimum:break
        details.append({**lane_ref(lane),'cap':caps[lane],'measurements':g['count'],
                        'control_discrepancies':g['control_errors'],'minimum_discrepancies':minimum,
                        'minimum_discrepancies_given_other_bounds':min_conditional,
                        'conditionally_conflicting_given_other_bounds':min_conditional is not None and min_conditional>caps[lane],
                        'minimum_relaxation_witness_discrepancies':best_errors,
                        'minimum_relaxation_witness_excess':max(0,best_errors-caps[lane])})
    phase_pools={phase:{'cap_sum':sum(caps[lane] for lane in active if lane[0]==phase),
                        'minimum_total_discrepancies':pooled_phase_min[phase]} for phase in PHASES}
    pool_cap=sum(caps[lane] for lane in active)
    return {'measurement_count':len(rows),'cost':sum(x['cost'] for x in rows),
            'compatible_observable_assignment_count':compatible.bit_count(),
            'compatible_full_table_count':compatible.bit_count()*(1<<reserved_count),
            'contradiction':not bool(compatible),'minimum_total_cap_excess':minimum_excess,
            'minimum_relaxation_witness':{p:(w>>i)&1 for i,p in enumerate(ids)},
            'minimum_relaxation_witness_total_discrepancies':best[1],
            'conflict_core_kind':'deletion_minimal_not_unique_or_minimum_cardinality' if core else None,
            'conflict_core':[lane_ref(lane) for lane in core],'lanes':details,
            'phase_pooled_diagnostic':phase_pools,
            'phase_pooled_diagnostic_consistent':all(r['minimum_total_discrepancies']<=r['cap_sum'] for r in phase_pools.values()),
            'global_pooled_diagnostic_consistent':minimum_total<=pool_cap,'global_pooled_cap_sum':pool_cap,
            'global_minimum_discrepancies':minimum_total,
            'pooling_authorized':False}


def assess(contract,contract_pin,design,design_pin,transcript,transcript_pin):
    observable,sources,controls,reserved_count=read_design(contract,contract_pin,design,design_pin)
    rows=_read_transcript(transcript,transcript_pin,design,design_pin)
    ids=tuple(sorted(observable))
    subsets=([x for x in rows if x['kind']=='point' and x['source']==design['primary_source']],
             [x for x in rows if x['kind']=='point'],rows)
    views={k:_view(z,ids,sources,controls,reserved_count) for k,z in zip(VIEWS,subsets)}
    counts=[views[k]['compatible_observable_assignment_count'] for k in VIEWS]
    if counts!=sorted(counts,reverse=True):raise ValueError('E-054 restrictions not monotonic')
    complete=len(rows)==len(design['schedule']);full=views[VIEWS[-1]]
    pins={'contract_sha256':contract_pin,'audit_design_sha256':design_pin,'audit_transcript_sha256':transcript_pin}
    decision='await_measurements' if not complete else 'premises_contested_conditionally' if full['contradiction'] else 'no_contradiction_detected'
    return {'scope':'experimental_advisory_replication_audit_only',**pins,'status':decision,'complete':complete,
            'observation_count':len(rows),'spent':sum(x['cost'] for x in rows),'balance':design['budget']-sum(x['cost'] for x in rows),
            'next_observation':None if complete else deepcopy(design['schedule'][len(rows)]),
            'views':views,'observable_point_count':len(ids),'reserved_point_count':reserved_count,
            'conditional_conflict_detected':full['contradiction'],
            'terminal_conflict_certificate_sha256':_digest({'schema':1,'kind':'conditional_replication_conflict',**pins,'view':full})
            if complete and full['contradiction'] else None,
            'source_fault_attributed':False,'error_bounds_verified':False,'control_truth_verified':False,
            'source_independence_verified':False,'stable_target_verified':False,'policy_chronology_verified':False,
            'reserved_outcomes_used':False,'observations_acquired':False,'previous_contract_reclassified':False,
            'prior_membership_decision_changed':False,'scientific_acceptance':False,'new_hypothesis_promoted':False}
