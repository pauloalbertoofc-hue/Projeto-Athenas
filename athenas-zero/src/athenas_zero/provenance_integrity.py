"""E-058: joint provenance-channel integrity audit with a prospective cost frontier."""
from __future__ import annotations
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from itertools import combinations, product

from .dependency_audit import _prepare as dependency_prepare, _reference_variant, NOMINAL, GUARDS as OLD_GUARDS
from .reference_audit import _sealed, prepare as reference_prepare, assess as reference_assess, VALID
from .shared_bias_controls import PHASES, NULL
from .portuguese import _digest
from .provenance import valid_id, valid_sha

INTACT='intact'
MODES=('trusted_markers','open_channels','ordinary_fixed','contrast_optimal')
GUARDS=OLD_GUARDS+('channel_integrity_verified','contrast_reference_verified')


def _classification(state):
    t,c=state
    return (t!=NOMINAL,c!=INTACT)


def _prediction(top,channel,probe,contrast):
    if contrast is None:
        return top['probe_predictions'][probe]^int(probe in channel['marker_flips'])
    nominal=top['probe_predictions'][contrast['target']] if contrast['kind']=='replicate' else contrast['expected']
    return nominal^int(contrast['id'] in channel['contrast_flips'])


def _signature_data(tops,channels,base_events,contrasts,caps):
    events={e['target']:(e['phase'],e['source']) for e in base_events}
    events.update({a['id']:(a['phase'],a['mechanism']) for a in contrasts.values()})
    ids=tuple(sorted(contrasts)); states=list(product(sorted(tops),sorted(channels)))
    predictions={state:{p:_prediction(tops[state[0]],channels[state[1]],p,contrasts.get(p))
                        for p in events} for state in states}
    pairs=[];base_separated=base_critical=0;patterns=Counter()
    for a,b in combinations(states,2):
        differences=[p for p in events if predictions[a][p]!=predictions[b][p]]
        critical=_classification(a)!=_classification(b)
        base_sep=any(sum(p not in contrasts and events[p]==lane for p in differences)>2*k for lane,k in caps.items())
        masks=tuple(sum(1<<i for i,p in enumerate(ids) if p in differences and events[p]==lane) for lane in caps)
        if base_sep:
            base_separated+=1;base_critical+=int(critical)
        else:
            patterns[(critical,masks)]+=1
        pairs.append((a,b,critical,base_sep,masks))
    compressed=tuple(sorted((crit,ms,count) for (crit,ms),count in patterns.items()))
    return ids,states,events,predictions,pairs,base_critical,base_separated,compressed


@lru_cache(maxsize=64)
def _optimize(costs,budget,caps,base_critical,base_total,patterns):
    """Exact lexicographic score optimum at every integer budget, then strict improvements."""
    n=len(costs); by_cost={}; cost_by_mask=[0]*(1<<n)
    for mask in range(1<<n):
        if mask:
            bit=mask&-mask;cost_by_mask[mask]=cost_by_mask[mask^bit]+costs[bit.bit_length()-1]
        cost=cost_by_mask[mask]
        if cost>budget:continue
        critical,total=base_critical,base_total
        for is_critical,masks,count in patterns:
            if any((mask&m).bit_count()>2*k for m,k in zip(masks,caps)):
                total+=count;critical+=count*int(is_critical)
        ids=tuple(i for i in range(n) if mask&(1<<i));key=(-critical,-total,ids)
        if cost not in by_cost or key<by_cost[cost][0]:by_cost[cost]=(key,mask)
    frontier=[];best=None
    for cost,(key,mask) in sorted(by_cost.items()):
        score=(-key[0],-key[1])
        if best is None or score>best:
            frontier.append((cost,*score,mask));best=score
    return tuple(frontier)


def _prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    _sealed(design,design_pin,{'schema','kind','contract_sha256','dependency_design','channel_profiles','contrast_mechanisms',
                              'contrasts','contrast_budget'},'provenance_integrity_design')
    if design['contract_sha256']!=contract_pin:raise ValueError('E-058 contract mismatch')
    dd=design['dependency_design'];dp={'schema':1,'kind':'dependency_audit_policy','design_sha256':_digest(dd),'mode':'discriminant_optimal'}
    dep,base,points,tops,probes,probe_caps=dependency_prepare(contract,contract_pin,dd,_digest(dd),dp,_digest(dp))
    selected=set(dep['selected_probe_ids'])
    rd=dd['reference_design'];bd=rd['base_design']
    occupied={x['id'] for x in bd['sources']+rd['mechanisms']+dd['probe_mechanisms']}
    reserved_ids={p['id'] for p in contract['points']}|{c['id'] for c in bd['controls']}|{a['id'] for a in rd['checks']}|set(probes)
    groups={}
    if not isinstance(design['contrast_mechanisms'],list) or not 1<=len(design['contrast_mechanisms'])<=4:
        raise ValueError('Invalid E-058 contrast mechanisms')
    for g in design['contrast_mechanisms']:
        if (not isinstance(g,dict) or set(g)!={'id','max_errors'} or not valid_id(g['id'])
                or g['id'] in groups or g['id'] in occupied or not isinstance(g['max_errors'],dict)
                or set(g['max_errors'])!=set(PHASES) or any(type(v) is not int or not 0<=v<=2 for v in g['max_errors'].values())):
            raise ValueError('Invalid E-058 contrast mechanism')
        groups[g['id']]=g
    contrasts={}
    if not isinstance(design['contrasts'],list) or not 2<=len(design['contrasts'])<=12:
        raise ValueError('Invalid E-058 contrast catalog')
    for a in design['contrasts']:
        if (not isinstance(a,dict) or set(a)!={'id','target','kind','expected','mechanism','phase','role','cost'}
                or not valid_id(a['id']) or a['id'] in reserved_ids or a['id'] in contrasts
                or not valid_id(a['target']) or a['target'] not in selected or not valid_id(a['mechanism']) or a['mechanism'] not in groups
                or a['phase']!=probes[a['target']]['phase'] or a['role'] not in ('ordinary','discriminant')
                or a['kind'] not in ('replicate','challenge') or type(a['cost']) is not int or not 1<=a['cost']<=5
                or (a['kind']=='replicate' and a['expected'] is not None)
                or (a['kind']=='challenge' and (type(a['expected']) is not int or a['expected'] not in (0,1)))):
            raise ValueError('Invalid E-058 contrast')
        contrasts[a['id']]=a
    budget=design['contrast_budget']
    if ({a['role'] for a in contrasts.values()}!={'ordinary','discriminant'} or type(budget) is not int or not 0<=budget<=60
            or sum(a['cost'] for a in contrasts.values() if a['role']=='ordinary')>budget):
        raise ValueError('E-058 ordinary contrast unaffordable')
    channels={};defs=set()
    if not isinstance(design['channel_profiles'],list) or not 2<=len(design['channel_profiles'])<=6:
        raise ValueError('Invalid E-058 channel profiles')
    for c in design['channel_profiles']:
        if (not isinstance(c,dict) or set(c)!={'id','marker_flips','contrast_flips'} or not valid_id(c['id']) or c['id'] in channels
                or not isinstance(c['marker_flips'],list) or not isinstance(c['contrast_flips'],list)
                or any(not valid_id(p) or p not in probes for p in c['marker_flips'])
                or any(not valid_id(p) or p not in contrasts for p in c['contrast_flips'])
                or c['marker_flips']!=sorted(set(c['marker_flips'])) or c['contrast_flips']!=sorted(set(c['contrast_flips']))
                or (c['id']==INTACT)!=(not c['marker_flips'] and not c['contrast_flips'])):
            raise ValueError('Invalid E-058 channel profile')
        key=(tuple(c['marker_flips']),tuple(c['contrast_flips']))
        if key in defs:raise ValueError('Duplicate E-058 channel profile')
        defs.add(key);channels[c['id']]=c
    if INTACT not in channels:raise ValueError('Missing E-058 intact comparator')
    _sealed(policy,policy_pin,{'schema','kind','design_sha256','mode'},'provenance_integrity_policy')
    if policy['design_sha256']!=design_pin or policy['mode'] not in MODES:raise ValueError('Invalid E-058 policy')
    caps={**probe_caps,**{(phase,m):groups[m]['max_errors'][phase] for phase in PHASES for m in sorted(groups)}}
    base_events=[e for e in dep['binding']['schedule'] if e['kind']=='provenance']
    ids,states,events,predictions,pairs,bc,bt,patterns=_signature_data(tops,channels,base_events,contrasts,caps)
    frontier_raw=_optimize(tuple(contrasts[i]['cost'] for i in ids),budget,tuple(caps.values()),bc,bt,patterns)
    frontier=[{'contrast_cost':cost,'critical_pairs_separated':critical,'all_pairs_separated':total,
               'contrast_ids':[p for i,p in enumerate(ids) if mask&(1<<i)]} for cost,critical,total,mask in frontier_raw]
    mode=policy['mode']
    if mode=='contrast_optimal':chosen=frontier[-1]['contrast_ids']
    elif mode=='ordinary_fixed':chosen=sorted(a['id'] for a in contrasts.values() if a['role']=='ordinary')
    else:chosen=[]
    chosen_mask=sum(1<<i for i,p in enumerate(ids) if p in chosen)
    critical_total=sum(crit for _,_,crit,_,_ in pairs);count=critical_count=0;unresolved=[]
    observed_ids=[e['target'] for e in base_events]+chosen
    for a,b,critical,base_sep,ms in pairs:
        sep=base_sep or any((chosen_mask&m).bit_count()>2*k for m,k in zip(ms,caps.values()))
        count+=int(sep);critical_count+=int(critical and sep)
        if critical and not sep:
            # An explicit common response across all selected markers/contrasts.
            w={p:predictions[a][p] for p in observed_ids}
            for lane,k in caps.items():
                diff=[p for p in observed_ids if events[p]==lane and predictions[a][p]!=predictions[b][p]]
                for p in diff[:k]:w[p]=predictions[b][p]
            unresolved.append({'left':list(a),'right':list(b),'common_response':w})
    schedule=[]
    for phase in PHASES:
        for e in dep['binding']['schedule']:
            if e['phase']==phase:schedule.append({**e,'id':f'm{len(schedule):03d}'})
        for p in chosen:
            a=contrasts[p]
            if a['phase']==phase:schedule.append({'id':f'm{len(schedule):03d}','phase':phase,'source':a['mechanism'],
                'kind':'contrast','target':p,'cost':a['cost']})
    binding={'schema':1,'kind':'provenance_integrity_binding','contract_sha256':contract_pin,'design_sha256':design_pin,
             'policy_sha256':policy_pin,'dependency_binding_sha256':dep['binding_sha256'],'selected_contrast_ids':chosen,'schedule':schedule}
    plan={'scope':'experimental_advisory_provenance_integrity_only','mode':mode,'binding':binding,'binding_sha256':_digest(binding),
          'selected_contrast_ids':chosen,'contrast_cost':sum(contrasts[p]['cost'] for p in chosen),'total_cost':sum(e['cost'] for e in schedule),
          'assumed_channel_ids':[INTACT] if mode=='trusted_markers' else sorted(channels),
          'frontier':frontier,'critical_pairs_total':critical_total,'all_pairs_total':len(pairs),
          'critical_pairs_separated':critical_count,'all_pairs_separated':count,'unseparated_critical_pair_witnesses':unresolved,
          **dict.fromkeys(GUARDS,False)}
    return plan,base,points,tops,channels,contrasts,caps


def prepare(contract,contract_pin,design,design_pin,policy,policy_pin):
    return _prepare(contract,contract_pin,design,design_pin,policy,policy_pin)[0]


def assess(contract,contract_pin,design,design_pin,policy,policy_pin,transcript,transcript_pin):
    plan,base,points,tops,channels,contrasts,caps=_prepare(contract,contract_pin,design,design_pin,policy,policy_pin)
    schedule=plan['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript,dict) or set(transcript)!={'schema','binding_sha256','observations'}
            or type(transcript['schema']) is not int or transcript['schema']!=1 or transcript['binding_sha256']!=plan['binding_sha256']
            or not isinstance(transcript['observations'],list) or len(transcript['observations'])>len(schedule)
            or _digest(transcript)!=transcript_pin):raise ValueError('Invalid or unbound E-058 transcript')
    observations=[];marker_obs={lane:[] for lane in caps};spent=0
    for o,e in zip(transcript['observations'],schedule):
        if (not isinstance(o,dict) or set(o)!={'measurement_id','observed'} or o['measurement_id']!=e['id']
                or type(o['observed']) is not int or o['observed'] not in (0,1)):
            raise ValueError('E-058 observations must be exact committed prefix')
        spent+=e['cost']
        if e['kind'] in ('provenance','contrast'):marker_obs[e['phase'],e['source']].append((e['target'],o['observed']))
        else:
            row=base['binding']['schedule'][len(observations)]
            observations.append({'measurement_id':row['id'],'observed':o['observed']})
    state_rows=[];quadruples=[];consensus={p:set() for p in points}
    for tid,top in sorted(tops.items()):
        audit=None
        for cid in plan['assumed_channel_ids']:
            channel=channels[cid]
            lanes=[{'phase':p,'mechanism':m,'cap':k,
                    'discrepancies':sum(y!=_prediction(top,channel,t,contrasts.get(t)) for t,y in marker_obs[p,m])}
                   for (p,m),k in caps.items()]
            ok=all(r['discrepancies']<=r['cap'] for r in lanes);exact=not any(r['discrepancies'] for r in lanes)
            pairs=[];values=None
            if ok:
                if audit is None:
                    rd,rpin,rp,ppin=_reference_variant(design['dependency_design']['reference_design'],top)
                    vp=reference_prepare(contract,contract_pin,rd,rpin,rp,ppin)
                    if vp['binding']['schedule']!=base['binding']['schedule']:raise ValueError('E-058 counterfactual schedule changed')
                    bt={'schema':1,'binding_sha256':vp['binding_sha256'],'observations':observations}
                    audit=reference_assess(contract,contract_pin,rd,rpin,rp,ppin,bt,_digest(bt))
                pairs=[{**row,'zero_local_errors_possible':row['zero_local_errors_possible'] and exact}
                       for row in audit['pairs'] if row['compatible']]
                if pairs:
                    values=audit['conditional_observable_consensus']
                    for p,y in values.items():consensus[p].update((0,1) if y is None else (y,))
                    quadruples.extend((tid,cid,row) for row in pairs)
            state_rows.append({'topology_id':tid,'channel_id':cid,'marker_contrast_compatible':ok,'lanes':lanes,
                               'compatible_pairs':pairs,'conditional_observable_consensus':values})
    tids=sorted({t for t,_,_ in quadruples});cids=sorted({c for _,c,_ in quadruples})
    states=sorted({(t,c) for t,c,_ in quadruples});cats=sorted({r['category'] for _,_,r in quadruples})
    complete=len(transcript['observations'])==len(schedule);valid=complete and bool(quadruples)
    conclusion={'conditional_hidden_dependency_required':valid and NOMINAL not in tids,
                'conditional_channel_compromise_required':valid and INTACT not in cids,
                'conditional_unique_topology':tids[0] if valid and len(tids)==1 else None,
                'conditional_unique_channel':cids[0] if valid and len(cids)==1 else None,
                'conditional_unique_joint_state':list(states[0]) if valid and len(states)==1 else None,
                'conditional_unique_category':cats[0] if valid and len(cats)==1 else None,
                'conditional_bias_required':valid and all(r['bias_id']!=NULL for _,_,r in quadruples),
                'conditional_reference_corruption_required':valid and all(r['reference_id']!=VALID for _,_,r in quadruples),
                'conditional_local_measurement_error_required':valid and not any(r['zero_local_errors_possible'] for _,_,r in quadruples),
                'conditional_unique_quadruple':[quadruples[0][0],quadruples[0][1],quadruples[0][2]['bias_id'],quadruples[0][2]['reference_id']]
                if valid and len(quadruples)==1 else None}
    pins={'contract_sha256':contract_pin,'design_sha256':design_pin,'policy_sha256':policy_pin,
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':transcript_pin}
    return {'scope':'experimental_advisory_provenance_integrity_only',**pins,'plan':plan,'complete':complete,
            'status':('await_measurements' if not complete else 'no_declared_quadruple_compatible' if not quadruples
                      else 'joint_state_identified_conditionally' if len(states)==1 else 'joint_state_ambiguous'),
            'next_observation':None if complete else deepcopy(schedule[len(transcript['observations'])]),
            'spent':spent,'observation_count':len(transcript['observations']),'states':state_rows,
            'compatible_topology_ids':tids,'compatible_channel_ids':cids,'compatible_joint_states':[list(s) for s in states],
            'compatible_categories':cats,**conclusion,
            'conditional_observable_consensus':{p:next(iter(v)) if len(v)==1 else None for p,v in consensus.items()},
            'conditional_audit_sha256':_digest({'schema':1,'kind':'provenance_integrity_terminal',**pins,'states':state_rows,
                'conclusion':conclusion}) if complete else None,**dict.fromkeys(GUARDS,False)}
