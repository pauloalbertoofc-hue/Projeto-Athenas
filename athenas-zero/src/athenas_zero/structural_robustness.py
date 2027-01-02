"""E-061: union of rival shared-failure structures, prospective design and replay."""
from __future__ import annotations
from collections import Counter
from itertools import combinations
from copy import deepcopy

from .adversarial_design import _prepare as design_prepare, _constraints, _separated, _frontier, SOURCE
from .adversarial_design import GUARDS as OLD_GUARDS
from .adversarial_certification import PROPERTIES, _property_values
from .dependency_audit import _reference_variant
from .reference_audit import _sealed, prepare as reference_prepare, assess as reference_assess
from .portuguese import _digest
from .provenance import valid_id, valid_sha

GUARDS=OLD_GUARDS+('failure_structure_verified','structure_catalog_complete_verified')
MODES=('fixed_e060','optimize')


def _feasible(groups,index,budget):
    out=[]
    for n in range(min(budget,len(groups))+1):
        for picked in combinations(sorted(groups),n):
            cost=sum(groups[g][0] for g in picked)
            if cost>budget:continue
            mask=0
            for g in picked:
                for t in groups[g][1]:mask|=1<<index[t]
            out.append((cost,picked,mask))
    return tuple(sorted(out))


def _unions(feasible_by_structure):
    # Canonical witness per feasible erasure, retaining model IDs.
    word_masks={}
    for sid,rows in sorted(feasible_by_structure.items()):
        for cost,picked,mask in rows:
            w=(sid,cost,picked,mask)
            if mask not in word_masks or w<word_masks[mask]:word_masks[mask]=w
    masks={}
    words=sorted(word_masks.values())
    for i,a in enumerate(words):
        for b in words[i:]:
            masks.setdefault(a[3]|b[3],(a,b))
    maximal=[]
    for m in sorted(masks,key=lambda m:(-m.bit_count(),m)):
        if not any(m&q==m for q in maximal):maximal.append(m)
    return tuple(sorted(maximal)),masks


def _prepare(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,extension,extension_pin,catalog,catalog_pin,strategy,strategy_pin):
    old_strategy={'schema':1,'kind':'adversarial_design_strategy','extension_sha256':extension_pin,'mode':'robust_optimal'}
    old,base,points,tops,channels,caps,ids,signatures,_=design_prepare(contract,contract_pin,design,design_pin,policy,policy_pin,
        envelope,envelope_pin,extension,extension_pin,old_strategy,_digest(old_strategy))
    _sealed(catalog,catalog_pin,{'schema','kind','extension_sha256','structures'},'shared_failure_catalog')
    if catalog['extension_sha256']!=extension_pin:raise ValueError('E-061 catalog bound to another extension')
    _sealed(strategy,strategy_pin,{'schema','kind','catalog_sha256','structure_ids','mode'},'structural_robustness_strategy')
    if strategy['catalog_sha256']!=catalog_pin or strategy['mode'] not in MODES:raise ValueError('Invalid E-061 strategy')
    candidates={a['id']:a for a in extension['candidates']};diverse={p for p,a in candidates.items() if a['role']=='diverse'}
    groups={g['id']:(g['cost'],set(g['targets'])) for g in envelope['groups']}
    groups.update({g['id']:(g['cost'],set()) for g in extension['groups']})
    for p,a in candidates.items():
        for g in a['group_ids']:groups[g][1].add(p)
    structures={};defs=set()
    if not isinstance(catalog['structures'],list) or not 2<=len(catalog['structures'])<=5:
        raise ValueError('Invalid E-061 structure catalog')
    for s in catalog['structures']:
        if (not isinstance(s,dict) or set(s)!={'id','added_groups'} or not valid_id(s['id']) or s['id'] in structures
                or not isinstance(s['added_groups'],list) or len(s['added_groups'])>2
                or (s['id']=='separated')!=(len(s['added_groups'])==0)):
            raise ValueError('Invalid E-061 structure')
        gs={**groups};footprints={tuple(sorted(v[1])) for v in gs.values()};definition=[]
        for g in s['added_groups']:
            if (not isinstance(g,dict) or set(g)!={'id','cost','targets'} or not valid_id(g['id']) or g['id'] in gs
                    or type(g['cost']) is not int or not 1<=g['cost']<=4 or not isinstance(g['targets'],list)
                    or len(g['targets'])<2 or any(not valid_id(p) or p not in diverse for p in g['targets'])
                    or g['targets']!=sorted(set(g['targets'])) or tuple(g['targets']) in footprints):
                raise ValueError('Invalid E-061 shared group')
            # Additional group must join at least two distinct original path memberships.
            if len({tuple(candidates[p]['group_ids']) for p in g['targets']})<2:raise ValueError('E-061 shared group must cross paths')
            footprints.add(tuple(g['targets']));gs[g['id']]=(g['cost'],set(g['targets']))
            definition.append((g['cost'],tuple(g['targets'])))
        key=tuple(sorted(definition))
        if key in defs:raise ValueError('Duplicate E-061 structural alternative')
        defs.add(key);structures[s['id']]=gs
    if 'separated' not in structures:raise ValueError('Missing E-061 separated comparator')
    active=strategy['structure_ids']
    if (not isinstance(active,list) or not active or any(not valid_id(s) or s not in structures for s in active)
            or active!=sorted(set(active)) or 'separated' not in active):
        raise ValueError('Invalid E-061 active structure set')
    budget=envelope['max_budget'];index={p:i for i,p in enumerate(ids)}
    feasible={s:_feasible(structures[s],index,budget) for s in active}
    unions,witnesses=_unions(feasible)
    own={s:_unions({s:rows})[0] for s,rows in feasible.items()}
    base_count=len(ids)-len(candidates);extra_ids=tuple(ids[base_count:])
    old_schedule=[e for e in old['binding']['schedule'] if e['kind']!='additional']
    lanes=tuple((sum(1<<index[e['target']] for e in old_schedule if e['kind'] in ('provenance','contrast') and (e['phase'],e['source'])==lane),k)
                for lane,k in caps.items())
    pairs=[];patterns=Counter()
    for a,b in combinations(signatures,2):
        diff=signatures[a]^signatures[b]
        important=(a[0]=='nominal',a[1]=='intact')!=(b[0]=='nominal',b[1]=='intact')
        joint=_constraints(diff,lanes,unions,base_count)
        individual={s:_constraints(diff,lanes,own[s],base_count) for s in active}
        pairs.append((a,b,important,joint,individual));patterns[important,joint]+=1
    ps=tuple(sorted((c,r,n) for (c,r),n in patterns.items()))
    frontier=[{'acquisition_cost':cost,'critical_pairs_separated':crit,'all_pairs_separated':total,
               'selected_ids':[p for i,p in enumerate(extra_ids) if mask>>i&1]}
              for cost,crit,total,mask in _frontier(tuple(candidates[p]['cost'] for p in extra_ids),extension['acquisition_budget'],ps)]
    selected=old['binding']['selected_ids'] if strategy['mode']=='fixed_e060' else frontier[-1]['selected_ids']
    chosen=sum(1<<i for i,p in enumerate(extra_ids) if p in selected)
    observed=((1<<base_count)-1)|(chosen<<base_count)
    separate=[(a,b,c) for a,b,c,r,_ in pairs if _separated(chosen,r)]
    per={s:{'critical_pairs_separated':0,'all_pairs_separated':0} for s in active};cross_only=0;cross_critical=0;overlaps=[]
    for a,b,c,r,rs in pairs:
        per_flags={s:_separated(chosen,rs[s]) for s in active}
        for s,yes in per_flags.items():
            per[s]['critical_pairs_separated']+=int(c and yes);per[s]['all_pairs_separated']+=int(yes)
        if _separated(chosen,r):continue
        if all(per_flags.values()):cross_only+=1;cross_critical+=int(c)
        if not c:continue
        diff=(signatures[a]^signatures[b])&observed
        u=next(u for u in unions if (diff&~u)>>base_count==0 and all((diff&~u&lm).bit_count()<=2*k for lm,k in lanes))
        fa,fb=witnesses[u];word=signatures[a]&observed
        word^=diff&fa[3]&~fb[3]
        for lm,k in lanes:
            rem=diff&~u&lm
            for _ in range(min(k,rem.bit_count())):
                bit=rem&-rem;word^=bit;rem^=bit
        overlaps.append({'left':list(a),'right':list(b),'left_structure':fa[0],'right_structure':fb[0],
            'left_failed_groups':list(fa[2]),'right_failed_groups':list(fb[2]),'common_response':{p:(word>>i)&1 for i,p in enumerate(ids) if observed>>i&1}})
    schedule=deepcopy(old_schedule)
    for p in selected:schedule.append({'id':f'm{len(schedule):03d}','phase':'validation','source':SOURCE,'kind':'additional','target':p,'cost':candidates[p]['cost']})
    binding={'schema':1,'kind':'structural_robustness_binding','e060_robust_binding_sha256':old['binding_sha256'],
             'catalog_sha256':catalog_pin,'strategy_sha256':strategy_pin,'active_structure_ids':active,'selected_ids':selected,'schedule':schedule}
    plan={'scope':'experimental_advisory_structural_robustness_only','binding':binding,'binding_sha256':_digest(binding),
          'mode':strategy['mode'],'failure_budget':budget,'acquisition_budget':extension['acquisition_budget'],
          'additional_cost':sum(candidates[p]['cost'] for p in selected),'total_experimental_cost':sum(e['cost'] for e in schedule),
          'critical_pairs_total':sum(c for _,_,c,_,_ in pairs),'all_pairs_total':len(pairs),
          'union_critical_pairs_separated':sum(c for _,_,c in separate),'union_all_pairs_separated':len(separate),
          'per_structure_separation':per,'cross_structure_only_overlap_pairs':cross_only,'cross_structure_only_overlap_critical_pairs':cross_critical,
          'frontier':frontier,'unseparated_critical_pair_witnesses':overlaps,
          'feasible_subsets_by_structure':{s:len(rows) for s,rows in feasible.items()},**dict.fromkeys(GUARDS,False)}
    return plan,base,points,tops,channels,caps,ids,signatures,feasible


def prepare(*args):return _prepare(*args)[0]


def _summary(candidates,points,complete):
    props={};consensus={p:None for p in points}
    for i,k in enumerate(PROPERTIES):
        found={_property_values(q)[i] for q,_ in candidates}
        props[k]='await_measurements' if not complete else 'no_compatible_model' if not found else 'ambiguous' if len(found)==2 else 'certified_true' if True in found else 'certified_false'
    if complete and candidates:
        for p in points:
            vals=set()
            for _,v in candidates:vals.update((0,1) if v[p] is None else (v[p],))
            if len(vals)==1:consensus[p]=next(iter(vals))
    return {'compatible_quadruple_count':len({q for q,_ in candidates}),'properties':props,'conditional_observable_consensus':consensus}


def assess(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,extension,extension_pin,catalog,catalog_pin,strategy,strategy_pin,transcript,transcript_pin):
    plan,base,points,tops,channels,caps,ids,signatures,feasible=_prepare(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,
              extension,extension_pin,catalog,catalog_pin,strategy,strategy_pin)
    schedule=plan['binding']['schedule'];index={p:i for i,p in enumerate(ids)}
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','binding_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1 or transcript['binding_sha256']!=plan['binding_sha256']
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(schedule) or _digest(transcript)!=transcript_pin):
        raise ValueError('Invalid or unbound E-061 transcript')
    caps={**caps,('validation',SOURCE):0};lane_masks=dict.fromkeys(caps,0);obs=[];word=observed=spent=0
    for o,e in zip(transcript['observations'],schedule):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=e['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):raise ValueError('E-061 observations must be exact committed prefix')
        spent+=e['cost']
        if e['kind'] in ('provenance','contrast','additional'):
            bit=1<<index[e['target']];observed|=bit;lane_masks[e['phase'],e['source']]|=bit
            if o['observed']:word|=bit
        else:obs.append({'measurement_id':base['binding']['schedule'][len(obs)]['id'],'observed':o['observed']})
    states=[];all_candidates=[];per={s:[] for s in feasible}
    for tid,top in sorted(tops.items()):
        audit=None
        for cid in sorted(channels):
            diff=(word^signatures[tid,cid])&observed;minima={}
            for s,options in feasible.items():
                minimum=None
                for cost,picked,erased in options:
                    residual=diff&~erased
                    if all((residual&lane_masks[l]).bit_count()<=k for l,k in caps.items()):
                        minimum={'cost':cost,'failed_group_ids':list(picked),'residual_discrepancies':[
                            {'phase':p,'mechanism':m,'cap':k,'targets':sorted(i for j,i in enumerate(ids) if residual&lane_masks[p,m]&(1<<j))}
                            for (p,m),k in caps.items()]};break
                minima[s]=minimum
            pairs=[];values=None
            if any(v is not None for v in minima.values()):
                if audit is None:
                    rd,rp,pol,pp=_reference_variant(design['dependency_design']['reference_design'],top)
                    vp=reference_prepare(contract,contract_pin,rd,rp,pol,pp)
                    if vp['binding']['schedule']!=base['binding']['schedule']:raise ValueError('E-061 counterfactual schedule changed')
                    bt={'schema':1,'binding_sha256':vp['binding_sha256'],'observations':obs}
                    audit=reference_assess(contract,contract_pin,rd,rp,pol,pp,bt,_digest(bt))
                pairs=[q for q in audit['pairs'] if q['compatible']]
                if pairs:
                    values=audit['conditional_observable_consensus'];qs=[((tid,cid,q['bias_id'],q['reference_id']),values) for q in pairs]
                    all_candidates.extend(qs)
                    for s,v in minima.items():
                        if v is not None:per[s].extend(qs)
            states.append({'topology_id':tid,'channel_id':cid,'minimum_failure_by_structure':minima,
                           'compatible_base_pairs':pairs,'conditional_observable_consensus':values})
    complete=len(transcript['observations'])==len(schedule);joint=_summary(all_candidates,points,complete)
    by={s:_summary(q,points,complete) for s,q in per.items()}
    active=[s for s,q in per.items() if q]
    # Loss of certificate on a fixed history is distinct from a conflict.
    contingent=[k for k,v in joint['properties'].items() if v=='ambiguous' and any(q['properties'][k].startswith('certified_') for q in by.values())]
    pins={'binding_sha256':plan['binding_sha256'],'transcript_sha256':transcript_pin}
    return {'scope':plan['scope'],**pins,'plan':plan,'complete':complete,'spent':spent,'observation_count':len(transcript['observations']),
            'next_observation':None if complete else deepcopy(schedule[len(transcript['observations'])]),'states':states,
            **joint,'per_structure_results':by,'compatible_structure_ids':active,'structure_contingent_properties':contingent,
            'status':'await_measurements' if not complete else 'no_compatible_model' if not all_candidates else 'conditional_certificates' if any(v.startswith('certified_') for v in joint['properties'].values()) else 'abstain_all_properties',
            'terminal_certification_sha256':_digest({'schema':1,**pins,'states':states,'joint':joint,'per_structure':by}) if complete else None,
            **dict.fromkeys(GUARDS,False)}
