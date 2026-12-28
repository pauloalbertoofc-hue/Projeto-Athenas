"""E-030: frozen baselines, context-fit, role-fit, validation and evidence stress."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import Counter
from dataclasses import replace
from pathlib import Path
from athenas_zero import OperatorGrammar,TemporalContract,flat_tokens
from athenas_zero.contextual_function import (ContextModel,ContextualFunctionProposer,context_evidence,validate_evidence,mask_context)
from athenas_zero.functional_scope import (ModifierLexicon,FunctionalScopeProposer,fit_table,functional_key,CLASSES)
from athenas_zero.constituent_scope import ConstituentProposer
from athenas_zero.implicit_scope import chart_result,declared_roles,valid_role,MAX_SPAN
from athenas_zero.structured_scope import declared_result
from athenas_zero.portuguese import _digest
from train_implicit_scope import metrics,load
from train_functional_scope import measures,strata
from train_factored_events import write_or_verify
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/contextual_function_pt_v1/sentences.json'
OUT=ROOT/'models/contextual_function_pt_v1/contextual_function_v1.json';REPORT=ROOT/'experiments/results/contextual_function_v1.json';CASES=ROOT/'experiments/results/contextual_function_cases_v1.json'
OLD28=ROOT/'models/constituent_scope_pt_v1/constituent_scope_v1.json';OLD29=ROOT/'models/functional_scope_pt_v1/functional_scope_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json';CONTRACT=ROOT/'examples/temporal/contract.json'
SPLITS=('gen_train','guard_train','gen_validation','guard_validation','calibration','test');MINIMA=(1,2,3);MOD_MIN=2
THRESHOLDS=(.55,.75,.9,.95,.98)
TARGETS={'coverage_min':.5,'each_positive_stratum_min':.5,'novel_min':.5,'risk_max':.1,'ood_max':.1,'each_refusal_stratum_max':.1,'false_unique_max':.1,'stress_positive_min':.5,'blind_removed_max':.1}
SPECIAL={'foil_missing','foil_context_only','foil_pair_only','foil_conflict','foil_duplicate','foil_context_conflict','foil_joint_corrupt'}


def read_data():
    obj=load(DATA);known=obj['known'];held=obj['holdout_owners'];bank=obj['support'];by={s:[] for s in SPLITS};seen=set();owners={};forms={};ids=set();labels={}
    train_context=set()
    for e in obj['context_train']:
        if known.get(e['word'])!=e['label']:raise ValueError('Context training uses unknown label/surface')
        m=mask_context(e['word'],e['text'])
        if m in train_context:raise ValueError('Duplicate masked context')
        train_context.add(m)
    for id,v in bank.items():
        validate_evidence(v)
        if id=='none':continue
        if any(mask_context(e['word'],e['text']) in train_context for e in v['contexts']):raise ValueError('Context template leakage')
    for r in obj['rows']:
        s=r['split'];t=flat_tokens(r['text'])
        if t in seen or r['id'] in ids or owners.setdefault(r['group'],s)!=s:raise ValueError('Sentence/group leakage')
        seen.add(t);ids.add(r['id']);g={};mods=set()
        if (r['topology']=='novel' and s!='test') or (r['topology']=='challenge' and s!='calibration'):raise ValueError('Topology leakage')
        for i,k in r['modifiers']:
            if not 0<=i<len(t) or i in mods or k not in CLASSES:raise ValueError('Modifier annotation')
            w=t[i];mods.add(i)
            if (w in known and known[w]!=k) or (w not in known and held.get(w)!=s) or labels.setdefault(w,k)!=k:raise ValueError('Surface leakage/conflict')
        if not r['declared_control'] and mods!={i for i,w in enumerate(t) if w in known or w in held}:raise ValueError('Incomplete modifier annotation')
        for i,j,k in r['roles']:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or not valid_role(t[i:j],k):raise ValueError('Invalid span')
            if k=='event' and not r['declared_control'] and forms.setdefault(t[i:j],s)!=s:raise ValueError('Event leakage')
            g.setdefault((i,j),set()).add(k)
        g={ij:tuple(sorted(v)) for ij,v in g.items()};gold=chart_result(t,g)['signatures']
        if gold!=r['structural_gold'] or r['gold']!=([] if r['require_refusal'] else gold):raise ValueError('Structural/operational gold mismatch '+r['id'])
        ev=bank[r['evidence_id']]
        if r['evidence_id']!='none' and (s not in ('gen_validation','guard_validation','calibration','test') or not r['evidence_id'].startswith(s+'_')):raise ValueError('Witness split leakage')
        if any(e['word'] not in t or held.get(e['word'])!=s for e in ev['contexts']+ev['pairs']):raise ValueError('Evidence must concern held-out target word')
        by[s].append((r,t,g))
    return obj,by,labels


def context_validation(rows,bank,labels,model):
    examples={}
    for r,t,g in rows:
        if r['stratum'] in SPECIAL or r['evidence_id']=='none':continue
        ev=bank[r['evidence_id']]
        for e in ev['contexts']:examples[(r['evidence_id'],e['word'])]=(ev['contexts'],t)
    trials=[]
    for th in THRESHOLDS:
        c=Counter()
        for (_,w),(items,t) in sorted(examples.items()):
            k,why,n=context_evidence(w,items,model,th,t);c['total']+=1;c['correct']+=k==labels[w];c['abstained']+=k is None;c['wrong']+=k is not None and k!=labels[w]
        trials.append({'threshold':th,**{k:c[k] for k in ('total','correct','abstained','wrong')}})
    chosen=max(trials,key=lambda x:(x['correct'],-x['wrong'],x['threshold']))
    return chosen['threshold'],trials


def evaluate(rows,model,g,c,bank,mode='consensus'):
    return [model.propose(g,c,r['text'],bank[r['evidence_id']],mode) for r,_,_ in rows]


def evidence_stress(rows,pred,model,g,c,bank):
    # Compare candidate against a fresh pairs-only forest, never against gold at inference.
    counts={};cases=[]
    for (r,t,roles),p in zip(rows,pred):
        if r['declared_control']:continue
        gold=tuple(r['gold']);actual=tuple(p['signatures']);v={}
        if gold:v['complete',gold]=True
        if len(gold)>1:
            for sig in gold:v['blind_removed',tuple(x for x in gold if x!=sig)]=False
        if actual and set(actual)!=set(gold):v['wrong_natural',actual]=False
        if not v:continue
        critic=model.propose(g,c,r['text'],bank[r['evidence_id']],'pairs')['signatures']
        for (kind,sigs),label in sorted(v.items()):
            ok=bool(critic and len(sigs)==len(set(sigs)) and set(critic)==set(sigs));k='positive' if label else 'negative'
            for group in ('all',kind):counts.setdefault(group,Counter())[k]+=1;counts[group][k+'_accepted']+=ok
            cases.append({'id':r['id'],'kind':kind,'candidate':list(sigs),'label':label,'accepted':ok})
    report={}
    for k,v in sorted(counts.items()):
        d={x:v[x] for x in ('positive','negative','positive_accepted','negative_accepted')}
        for z in ('positive','negative'):d[z+'_rate']=d[z+'_accepted']/d[z] if d[z] else None
        report[k]=d
    return report,cases


def gate(m,st,ss,top):
    ge=lambda x,y:x is not None and x>=y
    le=lambda x,y:x is not None and x<=y
    c={'coverage':ge(m['supported_coverage'],.5),'risk':le(m['set_risk'],.1),'ood':le(m['ood_rate'],.1),'false_unique':le(m['false_unique_rate'],.1),top:ge(st[top]['supported_coverage'],.5),
       'stress_positive':ge(ss['all']['positive_rate'],.5),'blind_removed':le(ss.get('blind_removed',{}).get('negative_rate'),.1),'stress_negative':le(ss['all']['negative_rate'],.1)}
    for k,v in st.items():
        if k.startswith('foil_'):c[k]=le(v['ood_rate'],.1)
        if k.startswith(('known_','unseen_')) or k in ('intent','ambiguity'):c[k]=ge(v['supported_coverage'],.5)
    return c


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    g=OperatorGrammar.from_object(load(GRAMMAR));c=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(g,c);gh=_digest(g.to_object())
    old28=ConstituentProposer.from_object(load(OLD28));old29=FunctionalScopeProposer.from_object(load(OLD29));assert old28.grammar_sha256==old29.grammar_sha256==gh
    obj,rows,labels=read_data();bank=obj['support'];print('validated',{k:len(v) for k,v in rows.items()},flush=True)
    context=ContextModel.fit(obj['context_train']);th,ct=context_validation(rows['gen_validation'],bank,labels,context)
    gl=ModifierLexicon.fit(rows['gen_train']);cl=ModifierLexicon.fit(rows['guard_train']);assert set(w for w,_,_ in gl.entries)==set(w for w,_,_ in cl.entries)==set(obj['known'])
    gt=fit_table(rows['gen_train'],lambda w,k:functional_key(w,k,gl,'exact',MOD_MIN),'invariant');ctab=fit_table(rows['guard_train'],lambda w,k:functional_key(w,k,cl,'exact',MOD_MIN),'invariant')
    provisional=ContextualFunctionProposer(context,gl,cl,gt,ctab,th,1,1,MOD_MIN,gh)
    report={'schema':1,'experiment':'E-030','targets':TARGETS,'corpus_sha256':_digest(obj),'frozen_E028_sha256':_digest(old28.to_object()),'frozen_E029_sha256':_digest(old29.to_object()),'grammar_sha256':gh,
        'splits':{k:len(v) for k,v in rows.items()},'parameters':{'context_training':len(obj['context_train']),'context_cues':len(context.entries),'generator_keys':len(gt.entries),'critic_keys':len(ctab.entries),'modifier_minimum':MOD_MIN,'minimum_witnesses':2},'validation':{'context_threshold':th,'context_grid':ct}}
    chosen={}
    for mode,part,field in (('context','gen_validation','minimum'),('pairs','guard_validation','critic_minimum')):
        # Threshold selection on trustworthy witnesses and ordinary syntactic foils;
        # channel-only ablations are not supposed to solve missing other channel.
        q=[r for r in rows[part] if r[0]['stratum'] not in SPECIAL];grid=[]
        for n in MINIMA:
            pp=evaluate(q,replace(provisional,**{field:n}),g,c,bank,mode);m=measures(q,pp);grid.append({'minimum':n,'metrics':m})
        best=max(grid,key=lambda x:(x['metrics']['supported_exact'],-x['metrics']['wrong_set'],-x['metrics']['ood_accept'],x['minimum']));chosen[field]=best['minimum'];report['validation'][mode]={'grid':grid,'selected':best['minimum']}
    model=replace(provisional,**chosen);report['checkpoint_sha256']=write_or_verify(OUT,model.to_object(),a.write_report)
    cal=rows['calibration'];pp=evaluate(cal,model,g,c,bank);m=measures(cal,pp);st=strata(cal,pp);ss,_=evidence_stress(cal,pp,model,g,c,bank);ch=gate(m,st,ss,'challenge')
    report['calibration']={'metrics':m,'strata':st,'stress':ss,'checks':ch,'pass':all(ch.values())};print('frozen',th,chosen,'calibration',ch,flush=True)
    test=rows['test'];pred={'declared':[declared_result(t,decl) for _,t,_ in test], 'oracle':[{'signatures':r['gold'],'reason':None} for r,_,_ in test],
        'E028':[old28.propose(g,c,r['text']) for r,_,_ in test],'E029':[old29.propose(g,c,r['text']) for r,_,_ in test]}
    for mode in ('none','context','pairs','consensus'):pred[mode]=evaluate(test,model,g,c,bank,mode)
    mm={k:measures(test,v) for k,v in pred.items()};st={k:strata(test,v) for k,v in pred.items()};ss,details=evidence_stress(test,pred['consensus'],model,g,c,bank);ch=gate(mm['consensus'],st['consensus'],ss,'novel')
    examples={}
    for (r,t,roles),p in zip(test,pred['consensus']):examples.setdefault((p['status'],p['source'],p['reason']), (r,p))
    cli=[]
    with tempfile.TemporaryDirectory() as d:
        for r,p in examples.values():
            path=Path(d)/'evidence.json';path.write_text(json.dumps(bank[r['evidence_id']],ensure_ascii=False));q=subprocess.run([sys.executable,'-m','athenas_zero','contextual-function-set','--grammar',str(GRAMMAR),'--contract',str(CONTRACT),'--checkpoint',str(OUT),'--text',r['text'],'--evidence',str(path)],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
            o=json.loads(q.stdout);ok=q.returncode==(0 if p['status']=='proposed' else 4) and all(o.get(k)==v for k,v in p.items()) and not {'state','trace','initial','terminal'}&o.keys();cli.append({'id':r['id'],'pass':ok})
    if not all(q['pass'] for q in cli):raise ValueError('CLI mismatch')
    report['test']={'metrics':mm,'strata':st,'stress':ss,'checks':ch,'cli':cli};report['target_pass']=report['calibration']['pass'] and all(ch.values())
    cases={'schema':1,'experiment':'E-030','test':[{'id':r['id'],'text':r['text'],'stratum':r['stratum'],'topology':r['topology'],'gold':r['gold'],'structural_gold':r['structural_gold'],'evidence_id':r['evidence_id'],'predictions':{k:v[i]['signatures'] for k,v in pred.items()},'context_evidence':pred['consensus'][i]['context_evidence'],'pair_evidence':pred['consensus'][i]['pair_evidence'],'needs_evidence':pred['consensus'][i]['needs_evidence']} for i,(r,t,roles) in enumerate(test)],'stress':details}
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print('test',json.dumps({k:{x:v[x] for x in ('supported_exact','ood_accept','wrong_set','any_candidate')} for k,v in mm.items()}),flush=True);print('test checks',ch,'target_pass',report['target_pass'],'CLI',len(cli),flush=True)
if __name__=='__main__':main()
