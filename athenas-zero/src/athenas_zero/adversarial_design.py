"""E-060: prospectively select extra observations against bounded premise failures."""
from __future__ import annotations
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from copy import deepcopy

from .adversarial_certification import _prepare as prior_prepare, _property_values, PROPERTIES, GUARDS as OLD_GUARDS
from .provenance_integrity import _prediction
from .dependency_audit import _reference_variant
from .reference_audit import _sealed, prepare as reference_prepare, assess as reference_assess
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MODES=('base_only','ordinary_fixed','zero_failure_optimal','robust_optimal')
GUARDS=OLD_GUARDS+('additional_path_independence_verified','robust_design_physically_validated')
SOURCE='e060_additional'


@lru_cache(maxsize=1024)
def _constraints(diff, lanes, union_masks, base_count):
    """Minimal masks that must each be hit by a selected extra difference."""
    masks=set()
    for union in union_masks:
        rest=diff & ~union
        if all((rest&lane).bit_count()<=2*k for lane,k in lanes):
            masks.add(rest>>base_count)
    minimal=[]
    for m in sorted(masks,key=lambda m:(m.bit_count(),m)):
        if not any(q&m==q for q in minimal):minimal.append(m)
    return tuple(sorted(minimal))


def _separated(chosen, constraints):
    # Empty constraint list: already separated. A zero mask: impossible.
    return all(chosen&m for m in constraints)


@lru_cache(maxsize=64)
def _frontier(costs,budget,patterns):
    by_cost={}
    for mask in range(1<<len(costs)):
        ids=tuple(i for i in range(len(costs)) if mask>>i&1);cost=sum(costs[i] for i in ids)
        if cost>budget:continue
        important=total=0
        for critical,requirements,count in patterns:
            if _separated(mask,requirements):total+=count;important+=count*critical
        key=(-important,-total,ids)
        if cost not in by_cost or key<by_cost[cost][0]:by_cost[cost]=(key,mask)
    result=[];best=None
    for cost,(key,mask) in sorted(by_cost.items()):
        score=(-key[0],-key[1])
        if best is None or score>best:result.append((cost,*score,mask));best=score
    return tuple(result)


def _prepare(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,extension,extension_pin,strategy,strategy_pin):
    prior,base,points,tops,channels,contrasts,caps,_=prior_prepare(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin)
    _sealed(extension,extension_pin,{'schema','kind','adversarial_binding_sha256','groups','candidates','acquisition_budget'},'adversarial_design_extension')
    if extension['adversarial_binding_sha256']!=prior['binding_sha256']:raise ValueError('E-060 extension bound to another plan')
    _sealed(strategy,strategy_pin,{'schema','kind','extension_sha256','mode'},'adversarial_design_strategy')
    if strategy['extension_sha256']!=extension_pin or strategy['mode'] not in MODES:raise ValueError('Invalid E-060 strategy')
    old_schedule=prior['binding']['schedule'];base_markers=[e for e in old_schedule if e['kind'] in ('provenance','contrast')]
    base_ids=[e['target'] for e in base_markers];known={e['target'] for e in old_schedule}
    probes={e['target'] for e in base_markers if e['kind']=='provenance'}
    if SOURCE in {e['source'] for e in old_schedule}:raise ValueError('E-060 reserved mechanism collision')
    # IDs cannot shadow any reserved, unselected or prior target.
    known|={p['id'] for p in contract['points']}|{p['id'] for p in design['dependency_design']['probes']}|set(contrasts)
    known|={x['id'] for x in design['dependency_design']['reference_design']['base_design']['controls']}
    known|={x['id'] for x in design['dependency_design']['reference_design']['checks']}
    groups={g['id']:{'cost':g['cost'],'targets':set(g['targets'])} for g in envelope['groups']}
    if not isinstance(extension['groups'],list) or not 1<=len(extension['groups'])<=6:raise ValueError('Invalid E-060 extra groups')
    extra_groups=set()
    for g in extension['groups']:
        if (not isinstance(g,dict) or set(g)!={'id','cost'} or not valid_id(g['id']) or g['id'] in groups
                or type(g['cost']) is not int or not 1<=g['cost']<=4):raise ValueError('Invalid E-060 group')
        groups[g['id']]={'cost':g['cost'],'targets':set()};extra_groups.add(g['id'])
    if len(groups)>14:raise ValueError('Too many E-060 groups')
    candidates={}
    if not isinstance(extension['candidates'],list) or not 2<=len(extension['candidates'])<=12:raise ValueError('Invalid E-060 candidates')
    for a in extension['candidates']:
        if (not isinstance(a,dict) or set(a)!={'id','target','kind','expected','channel_flips','group_ids','role','cost'}
                or not valid_id(a['id']) or a['id'] in known or a['id'] in candidates
                or not valid_id(a['target']) or a['target'] not in probes or a['kind'] not in ('replicate','challenge')
                or (a['kind']=='replicate' and a['expected'] is not None)
                or (a['kind']=='challenge' and (type(a['expected']) is not int or a['expected'] not in (0,1)))
                or not isinstance(a['channel_flips'],list) or any(not valid_id(x) or x not in channels or x=='intact' for x in a['channel_flips'])
                or a['channel_flips']!=sorted(set(a['channel_flips']))
                or not isinstance(a['group_ids'],list) or not a['group_ids']
                or any(not valid_id(g) or g not in groups for g in a['group_ids'])
                or a['group_ids']!=sorted(set(a['group_ids'])) or a['role'] not in ('ordinary','diverse')
                or type(a['cost']) is not int or not 1<=a['cost']<=5):raise ValueError('Invalid E-060 candidate')
        candidates[a['id']]=a
        for g in a['group_ids']:groups[g]['targets'].add(a['id'])
    if any(not groups[g]['targets'] for g in extra_groups):raise ValueError('Unused E-060 group')
    budget=extension['acquisition_budget']
    if (type(budget) is not int or not 0<=budget<=60 or {a['role'] for a in candidates.values()}!={'ordinary','diverse'}
            or sum(a['cost'] for a in candidates.values() if a['role']=='ordinary')>budget):raise ValueError('Invalid E-060 acquisition budget')
    ids=tuple(sorted(candidates));all_ids=base_ids+list(ids);index={p:i for i,p in enumerate(all_ids)}
    groupmask={g:sum(1<<index[t] for t in v['targets']) for g,v in groups.items()}
    b=envelope['max_budget']
    if b>3:raise ValueError('E-060 supports failure budgets up to 3')
    # Only subsets within the declared failure budget are relevant in E-060.
    feasible=[]
    for n in range(min(len(groups),b)+1):
        for picked in combinations(sorted(groups),n):
            cost=sum(groups[g]['cost'] for g in picked)
            if cost<=b:
                mask=0
                for g in picked:mask|=groupmask[g]
                feasible.append((cost,picked,mask))
    feasible.sort()
    # Each competing hypothesis may posit different failed groups.
    unions={}
    for a,z in combinations(feasible,2):
        unions.setdefault(a[2]|z[2],(a,z))
    for a in feasible:unions.setdefault(a[2],(a,a))
    # Superset unions dominate smaller ones for response overlap.
    maximal=[]
    for m in sorted(unions,key=lambda m:(-m.bit_count(),m)):
        if not any(m&q==m for q in maximal):maximal.append(m)
    union_masks=tuple(sorted(maximal));lanes=tuple((sum(1<<index[e['target']] for e in base_markers if (e['phase'],e['source'])==lane),k) for lane,k in caps.items())
    signatures={}
    for tid,cid in product(sorted(tops),sorted(channels)):
        top,ch=tops[tid],channels[cid]
        ys=[_prediction(top,ch,p,contrasts.get(p)) for p in base_ids]
        for p in ids:
            a=candidates[p];y=top['probe_predictions'][a['target']] if a['kind']=='replicate' else a['expected']
            ys.append(y^int(cid in a['channel_flips']))
        signatures[tid,cid]=sum(y<<i for i,y in enumerate(ys))
    pairs=[];patterns={False:Counter(),True:Counter()}
    for a,z in combinations(signatures,2):
        critical=(a[0]=='nominal',a[1]=='intact')!=(z[0]=='nominal',z[1]=='intact')
        diff=signatures[a]^signatures[z]
        robust=_constraints(diff,lanes,union_masks,len(base_ids));nominal=_constraints(diff,lanes,(0,),len(base_ids))
        pairs.append((a,z,critical,robust,nominal))
        patterns[True][critical,robust]+=1;patterns[False][critical,nominal]+=1
    def frontier(robust):
        ps=tuple(sorted((c,r,n) for (c,r),n in patterns[robust].items()))
        return [{'acquisition_cost':cost,'critical_pairs_separated':crit,'all_pairs_separated':total,
                 'selected_ids':[p for i,p in enumerate(ids) if mask>>i&1]}
                for cost,crit,total,mask in _frontier(tuple(candidates[p]['cost'] for p in ids),budget,ps)]
    fr=frontier(True);fn=frontier(False);mode=strategy['mode']
    chosen=(fr[-1]['selected_ids'] if mode=='robust_optimal' else fn[-1]['selected_ids'] if mode=='zero_failure_optimal'
            else sorted(p for p in ids if candidates[p]['role']=='ordinary') if mode=='ordinary_fixed' else [])
    mask=sum(1<<i for i,p in enumerate(ids) if p in chosen);crit_count=sum(c for _,_,c,_,_ in pairs)
    sep=[(a,z,c) for a,z,c,r,_ in pairs if _separated(mask,r)]
    nominal_sep=[(a,z,c) for a,z,c,_,r in pairs if _separated(mask,r)]
    # Explicit common responses for every unresolved critical pair. For a
    # maximal union witnessing overlap, restore two concrete failure subsets.
    chosen_all=(1<<len(base_ids))-1 | mask<<len(base_ids)
    witnesses=[]
    for a,z,c,r,_ in pairs:
        if not c or _separated(mask,r):continue
        diff=(signatures[a]^signatures[z])&chosen_all
        u=next(u for u in union_masks if (diff&~u)>>len(base_ids)==0 and all((diff&~u&lm).bit_count()<=2*k for lm,k in lanes))
        fa,fb=unions[u];word=signatures[a]&chosen_all
        # If A erases the disagreement and B does not, choose B's value.
        word^=diff&fa[2]&~fb[2]
        for lm,k in lanes:
            rem=diff&~u&lm
            for _ in range(min(k,rem.bit_count())):
                bit=rem&-rem;word^=bit;rem^=bit
        witnesses.append({'left':list(a),'right':list(z),'left_failed_groups':list(fa[1]),'right_failed_groups':list(fb[1]),
                          'common_response':{p:(word>>i)&1 for i,p in enumerate(all_ids) if chosen_all>>i&1}})
    schedule=deepcopy(old_schedule)
    for p in chosen:schedule.append({'id':f'm{len(schedule):03d}','phase':'validation','source':SOURCE,'kind':'additional','target':p,'cost':candidates[p]['cost']})
    binding={'schema':1,'kind':'adversarial_design_binding','adversarial_binding_sha256':prior['binding_sha256'],
             'extension_sha256':extension_pin,'strategy_sha256':strategy_pin,'schedule':schedule,'selected_ids':chosen}
    plan={'scope':'experimental_advisory_adversarial_design_only','binding':binding,'binding_sha256':_digest(binding),'mode':mode,
          'failure_budget':b,'acquisition_budget':budget,'additional_cost':sum(candidates[p]['cost'] for p in chosen),
          'total_experimental_cost':sum(e['cost'] for e in schedule),'critical_pairs_total':crit_count,'all_pairs_total':len(pairs),
          'robust_critical_pairs_separated':sum(c for _,_,c in sep),'robust_all_pairs_separated':len(sep),
          'zero_failure_critical_pairs_separated':sum(c for _,_,c in nominal_sep),'zero_failure_all_pairs_separated':len(nominal_sep),
          'robust_frontier':fr,'zero_failure_frontier':fn,'unseparated_critical_pair_witnesses':witnesses,
          'feasible_failure_subsets':len(feasible),**dict.fromkeys(GUARDS,False)}
    return plan,base,points,tops,channels,caps,all_ids,signatures,feasible


def prepare(*args):return _prepare(*args)[0]


def assess(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,extension,extension_pin,strategy,strategy_pin,transcript,transcript_pin):
    plan,base,points,tops,channels,caps,ids,signatures,feasible=_prepare(contract,contract_pin,design,design_pin,policy,policy_pin,envelope,envelope_pin,extension,extension_pin,strategy,strategy_pin)
    schedule=plan['binding']['schedule'];index={p:i for i,p in enumerate(ids)}
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','binding_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1 or transcript['binding_sha256']!=plan['binding_sha256']
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(schedule) or _digest(transcript)!=transcript_pin):
        raise ValueError('Invalid or unbound E-060 transcript')
    lane_masks={lane:0 for lane in caps};lane_masks['validation',SOURCE]=0;allcaps={**caps,('validation',SOURCE):0}
    obs=[];word=0;observed=0;spent=0
    for o,e in zip(transcript['observations'],schedule):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=e['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):raise ValueError('E-060 observations must be exact committed prefix')
        spent+=e['cost']
        if e['kind'] in ('provenance','contrast','additional'):
            bit=1<<index[e['target']];observed|=bit;lane_masks[e['phase'],e['source']]|=bit
            if o['observed']:word|=bit
        else:obs.append({'measurement_id':base['binding']['schedule'][len(obs)]['id'],'observed':o['observed']})
    candidates=[];states=[]
    for tid,top in sorted(tops.items()):
        audit=None
        for cid in sorted(channels):
            diff=(word^signatures[tid,cid])&observed;minimum=None
            for cost,groups,erased in feasible:
                residual=diff&~erased
                if all((residual&lane_masks[l]).bit_count()<=k for l,k in allcaps.items()):
                    minimum={'cost':cost,'failed_group_ids':list(groups),
                             'residual_discrepancies':[{ 'phase':p,'mechanism':m,'cap':k,'targets':sorted(i for j,i in enumerate(ids) if (residual & lane_masks[p,m] & (1<<j)))}
                                                       for (p,m),k in allcaps.items()]};break
            pairs=[];values=None
            if minimum is not None:
                if audit is None:
                    rd,rp,pol,pp=_reference_variant(design['dependency_design']['reference_design'],top)
                    vp=reference_prepare(contract,contract_pin,rd,rp,pol,pp)
                    if vp['binding']['schedule']!=base['binding']['schedule']:raise ValueError('E-060 counterfactual schedule changed')
                    bt={'schema':1,'binding_sha256':vp['binding_sha256'],'observations':obs}
                    audit=reference_assess(contract,contract_pin,rd,rp,pol,pp,bt,_digest(bt))
                pairs=[q for q in audit['pairs'] if q['compatible']]
                if pairs:
                    values=audit['conditional_observable_consensus']
                    candidates.extend((minimum['cost'],(tid,cid,q['bias_id'],q['reference_id']),values) for q in pairs)
            states.append({'topology_id':tid,'channel_id':cid,'minimum_failure_within_budget':minimum,
                           'compatible_base_pairs':pairs,'conditional_observable_consensus':values})
    complete=len(transcript['observations'])==len(schedule);props={}
    for i,key in enumerate(PROPERTIES):
        vals={_property_values(q)[i] for _,q,_ in candidates}
        props[key]='await_measurements' if not complete else 'no_compatible_model' if not vals else 'ambiguous' if len(vals)==2 else 'certified_true' if True in vals else 'certified_false'
    consensus={p:None for p in points}
    if complete and candidates:
        for p in points:
            vals=set()
            for _,_,v in candidates: vals.update((0,1) if v[p] is None else (v[p],))
            if len(vals)==1:consensus[p]=next(iter(vals))
    pins={'binding_sha256':plan['binding_sha256'],'transcript_sha256':transcript_pin}
    return {'scope':plan['scope'],**pins,'plan':plan,'complete':complete,'spent':spent,'observation_count':len(transcript['observations']),
            'next_observation':None if complete else deepcopy(schedule[len(transcript['observations'])]),'states':states,
            'compatible_quadruple_count':len(candidates),'properties':props,'conditional_observable_consensus':consensus,
            'status':'await_measurements' if not complete else 'no_compatible_model' if not candidates else 'conditional_certificates' if any(v.startswith('certified_') for v in props.values()) else 'abstain_all_properties',
            'terminal_certification_sha256':_digest({'schema':1,**pins,'states':states,'properties':props,'consensus':consensus}) if complete else None,
            **dict.fromkeys(GUARDS,False)}
