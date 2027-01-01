"""Independent E-051 oracle: direct full table Hamming and arithmetic predication."""
from itertools import product
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.countermodel_planning import prepare,plan_validation
from athenas_zero.partial_property_certification import assess
from athenas_zero.portuguese import _digest
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'partial_property_certification_v1'
OUT=ROOT/'experiments'/'results'/'partial_property_certification_v1.json'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))


def truth_on_table(prop,t):
    kind=prop['kind']
    if kind=='point_is':return int(t[prop['point']]==prop['value'])
    if kind=='implies':return int(not t[prop['antecedent']] or t[prop['consequent']])
    k=sum(t[p] for p in prop['points'])
    return int(k%2==prop['value']) if kind=='parity_is' else int(prop['lower']<=k<=prop['upper'])


def oracle(c,d,dt,vt,policy,family,r,replay):
    ids=sorted(x['id'] for x in c['points']);positions={p:i for i,p in enumerate(ids)}
    def encode(table):return sum(2**positions[p] for p,y in table.items() if y==1)
    def encobs(obs):
        t={x['point']:x['observed'] for x in obs};return sum(2**positions[p] for p in t),encode(t)
    dm,dy=encobs(dt['observations']);vm,vy=encobs(vt['observations'])
    dc,vc=d['discovery']['max_errors'],d['validation']['max_errors']
    known={sum(y*2**i for i,y in enumerate(row)) for row in family}
    patterns=[(sum(2**positions[p] for p,y in row['predictions'].items() if y is not None),encode(row['predictions']))
              for row in d['outside_patterns']]
    names=('internal','declared_external','residual');worlds=[[],[],[]]
    for w in range(2**len(ids)):
        if ((w^dy)&dm).bit_count()>dc or ((w^vy)&vm).bit_count()>vc:continue
        group=0 if w in known else 1 if any(((w^y)&mask)==0 for mask,y in patterns) else 2
        worlds[group].append(w)
    assert r['compatible_class_counts']==dict(zip(names,map(len,worlds)))
    assert r['compatible_table_count']==sum(map(len,worlds))==replay['compatible_table_count']
    assert r['membership_decision_unchanged']==replay['decision']
    assert r['conditional_membership_accepted_by_rule']==replay['conditional_membership_accepted_by_rule']
    assert r['next_observation']==replay['next_observation']
    terminal=replay['next_observation'] is None
    assert r['property_count']==len(policy['properties'])
    certified=0;checks=[]
    def witness(w,group):
        return {'classification':names[group],'table':{p:(w>>i)&1 for i,p in enumerate(ids)}}
    def unanimous(a,b):return 1 if a and not b else 0 if b and not a else None
    for prop,row in zip(policy['properties'],r['properties']):
        assert row['property']==prop
        kind=prop['kind'];out=[[],[]];mins=[None,None]
        if kind=='point_is':
            pos=positions[prop['point']];v=prop['value'];pred=lambda w:((w>>pos)&1)==v
        elif kind=='implies':
            a=positions[prop['antecedent']];b=positions[prop['consequent']];pred=lambda w:not(w&(1<<a)) or bool(w&(1<<b))
        else:
            mask=sum(1<<positions[p] for p in prop['points'])
            if kind=='parity_is':
                value=prop['value'];pred=lambda w:(w&mask).bit_count()%2==value
            else:
                lo,hi=prop['lower'],prop['upper'];pred=lambda w:lo<=(w&mask).bit_count()<=hi
        counts={}
        for group,ws in enumerate(worlds):
            yes=no=0
            for w in ws:
                bit=int(pred(w))
                if  bit:yes+=1
                else:no+=1
                if mins[bit] is None or w<mins[bit][0]:mins[bit]=(w,group)
            counts[names[group]]={'true':yes,'false':no}
        yes=sum(x['true'] for x in counts.values());no=sum(x['false'] for x in counts.values())
        value=unanimous(yes,no);internal=unanimous(counts['internal']['true'],counts['internal']['false'])
        decision='await_validation' if not terminal else 'conditional_property_supported' if value==1 else 'conditional_property_refuted' if value==0 else 'abstain'
        assert row['true_table_count']==yes and row['false_table_count']==no
        assert row['class_counts']==counts and row['invariant_value']==value and row['internal_only_invariant_value']==internal
        assert row['decision']==decision and row['internal_only_unanimity_not_certified']==(internal is not None and value is None)
        for val,key in [(0,'false_witness'),(1,'true_witness')]:
            assert row[key]==(witness(*mins[val]) if mins[val] is not None else None)
        if terminal and value is not None:
            certified+=1
            pins={k:r[k] for k in ('contract_sha256','joint_design_sha256','discovery_transcript_sha256','proposal_sha256',
                                  'validation_policy_sha256','validation_binding_sha256','validation_transcript_sha256','property_policy_sha256')}
            data={k:row[k] for k in ('property','invariant_value','true_table_count','false_table_count','class_counts','true_witness','false_witness')}
            assert row['certificate_sha256']==_digest({'schema':1,'kind':'conditional_partial_property_certificate',**pins,**data})
        else:assert row['certificate_sha256'] is None
        checks.append({'id':prop['id'],'kind':kind,'internal':internal,'universe':value})
    assert r['terminal_certified_property_count']==certified
    assert not any(r[k] for k in ('membership_guard_changed','operational_policy_changed','scientific_acceptance','observations_acquired',
                                  'reserved_outcomes_used','new_hypothesis_promoted','property_promoted_to_fact'))
    return checks


def simulate(case,outcomes,family,d_flips,v_flips,scenario,check_prefix=False):
    c,d,vp,pp=[case[k] for k in ('contract','design','validation_policy','property_policy')]
    dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
    while True:
        dr=run(discovery,c,d,dt)
        if not dr['next_observation']:break
        p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':outcomes[p]^int(len(dt['observations'])<d_flips)})
    prop=dr['proposal'];prep=run(prepare,c,d,dt,prop,vp)
    vt={'schema':1,'design_sha256':prep['binding_sha256'],'observations':[]}
    checked_prefix=0
    while True:
        vr=run(plan_validation,c,d,dt,prop,vp,vt)
        if not vr['next_observation']:break
        if check_prefix and not vt['observations']:
            prefix=run(assess,c,d,dt,prop,vp,vt,pp)
            oracle(c,d,dt,vt,pp,family,prefix,vr);checked_prefix=len(pp['properties'])
            assert prefix['terminal_certified_property_count']==0
        point=vr['next_observation']['point']
        vt['observations'].append({'point':point,'observed':outcomes[point]^int(len(vt['observations'])<v_flips)})
    result=run(assess,c,d,dt,prop,vp,vt,pp)
    checks=oracle(c,d,dt,vt,pp,family,result,vr)
    actual_d=sum(outcomes[x['point']]!=x['observed'] for x in dt['observations'])
    actual_v=sum(outcomes[x['point']]!=x['observed'] for x in vt['observations'])
    over=actual_d>d['discovery']['max_errors'] or actual_v>d['validation']['max_errors']
    assert scenario!='within_bounds' or not over
    return {'case':case['id'],'size':case['size'],'scenario':scenario,'d_errors':actual_d,'v_errors':actual_v,'over_bound':over,
            'discovery':dt['observations'],'validation':vt['observations'],'membership':result['membership_decision_unchanged'],
            'compatible_classes':result['compatible_class_counts'],'properties':checks,'prefix_checks':checked_prefix}


def summarize(rows):
    result={'trajectories':len(rows),'membership_abstentions':sum(x['membership']=='abstain' for x in rows),
            'membership_abstentions_with_partial_certification':sum(x['membership']=='abstain' and any(q['universe'] is not None for q in x['properties']) for x in rows),
            'property_checks':sum(len(x['properties']) for x in rows),'queries':{},'by_kind':{}}
    all_props=[q for x in rows for q in x['properties']]
    def metrics(props):
        out={}
        for method in ('internal','universe'):
            decided=[q for q in props if q[method] is not None]
            out[method]={'decided':len(decided),'false':sum(q[method]!=q['truth'] for q in decided),
                         'supported_true':sum(q[method]==1 for q in decided),'refuted_false':sum(q[method]==0 for q in decided),
                         'abstained':len(props)-len(decided)}
        out['internal_unanimity_contested']=sum(q['internal'] is not None and q['universe'] is None for q in props)
        out['universe_conclusions_without_internal_unanimity']=sum(q['universe'] is not None and q['internal'] is None for q in props)
        return out
    result['queries']=metrics(all_props)
    for kind in ('point_is','count_in_range','parity_is','implies'):
        result['by_kind'][kind]=metrics([q for q in all_props if q['kind']==kind])
    for size in (2,3,4):
        result[f'size_{size}']=metrics([q for x in rows if x['size']==size for q in x['properties']])
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    for i,case in enumerate(cases):
        family=oracle_family(case['contract']);d=case['design'];ans=outcomes[case['id']]
        assert set(ans)==set(d['discovery']['costs'])|set(d['validation']['costs'])
        for j,(df,vf) in enumerate([(0,0)] if case['size']==2 else product((0,1),repeat=2)):
            rows.append(simulate(case,ans,family,df,vf,'within_bounds',i==0 and j==0))
        rows.append(simulate(case,ans,family,d['discovery']['max_errors']+1,0,'over_bound_probe'))
    # No references are read during policy construction, acquisition or certification.
    refs=load(DATA/f'references_{split}.json');by_id={c['id']:c for c in cases}
    for row in rows:
        t=refs[row['case']]['truth'];props=by_id[row['case']]['property_policy']['properties']
        for q,p in zip(row['properties'],props):
            q['truth']=truth_on_table(p,t)
            if not row['over_bound'] and q['universe'] is not None:assert q['universe']==q['truth']
    within=[x for x in rows if x['scenario']=='within_bounds'];stress=[x for x in rows if x['scenario']=='over_bound_probe']
    violated=[x for x in stress if x['over_bound']]
    return {'worlds':len(cases),'within_bounds':summarize(within),'stress_all':summarize(stress),
            'stress_effective_violation':summarize(violated),'stress_not_effective_count':len(stress)-len(violated),
            'prefix_property_checks':sum(x['prefix_checks'] for x in rows),'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-051','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_property_invariance_only','scientific_acceptance':False,'reserved_outcomes_used_by_module':False,
            'new_hypothesis_promoted':False,'property_promoted_to_fact':False}
    OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        print(split,report[split]['worlds'],'worlds')
        for k in ('within_bounds','stress_all','stress_effective_violation'):
            s=report[split][k]
            print(k,{'trajectories':s['trajectories'],'membership_abstentions':s['membership_abstentions'],
                     'membership_abstentions_with_partial_certification':s['membership_abstentions_with_partial_certification'],
                     'property_checks':s['property_checks'],'queries':s['queries'],'by_kind':s['by_kind']})
