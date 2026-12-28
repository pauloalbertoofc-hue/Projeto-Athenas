"""E-029: controlled independent selection, held-out surfaces and topology."""
from __future__ import annotations
import argparse,json,os,subprocess,sys
from collections import Counter
from pathlib import Path
from athenas_zero import OperatorGrammar,TemporalContract,flat_tokens
from athenas_zero.functional_scope import (ModifierLexicon,FunctionalScopeProposer,functional_key,literal_key,fit_table,
    functional_roles,literal_roles,compare_forest,POLICIES,CLASSES)
from athenas_zero.constituent_scope import ConstituentProposer,forest
from athenas_zero.implicit_scope import chart_result,declared_roles,valid_role,MAX_SPAN
from athenas_zero.structured_scope import declared_result,result
from athenas_zero.portuguese import _digest
from train_implicit_scope import metrics,load
from train_factored_events import write_or_verify
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/functional_scope_pt_v1/sentences.json'
OLD=ROOT/'models/constituent_scope_pt_v1/constituent_scope_v1.json';OUT=ROOT/'models/functional_scope_pt_v1/functional_scope_v1.json'
REPORT=ROOT/'experiments/results/functional_scope_v1.json';CASES=ROOT/'experiments/results/functional_scope_cases_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json';CONTRACT=ROOT/'examples/temporal/contract.json'
SPLITS=('gen_train','guard_train','gen_validation','guard_validation','calibration','test')
MINIMA=(1,2,3);MOD_MIN=2
TARGETS={'overall_coverage_min':.5,'known_stratum_coverage_min':.5,'unseen_neutral_coverage_min':.5,'unseen_possible_coverage_min':.5,
         'novel_coverage_min':.5,'ood_max':.1,'each_foil_max':.1,'risk_max':.1,'false_unique_max':.1,'stress_positive_min':.5,'stress_negative_max':.1}


def load_rows():
    obj=load(DATA);by={s:[] for s in SPLITS};seen=set();ids=set();owners={};forms={};modlabels={};known=obj['shared_modifier_labels'];held=obj['holdout_owners']
    for r in obj['rows']:
        s=r['split'];t=flat_tokens(r['text'])
        if t in seen or r['id'] in ids or owners.setdefault(r['group'],s)!=s:raise ValueError('Sentence/group leakage')
        seen.add(t);ids.add(r['id']);g={};mods=set()
        if (r['topology']=='novel' and s!='test') or (r['topology']=='challenge' and s!='calibration'):raise ValueError('Topology leakage')
        for i,k in r['modifiers']:
            if not 0<=i<len(t) or i in mods or k not in CLASSES:raise ValueError('Modifier annotation')
            mods.add(i);w=t[i]
            if (w in known and known[w]!=k) or (w not in known and held.get(w)!=s) or modlabels.setdefault(w,k)!=k:raise ValueError('Modifier lexical leakage/conflict')
        if not r['declared_control'] and mods!={i for i,w in enumerate(t) if w in known or w in held}:raise ValueError('Missing modifier annotation')
        for i,j,k in r['roles']:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or not valid_role(t[i:j],k):raise ValueError('Invalid span')
            if k=='event' and not r['declared_control'] and forms.setdefault(t[i:j],s)!=s:raise ValueError('Event split leakage')
            g.setdefault((i,j),set()).add(k)
        g={ij:tuple(sorted(v)) for ij,v in g.items()}
        if chart_result(t,g)['signatures']!=r['gold']:raise ValueError('Gold/chart mismatch '+r['id'])
        by[s].append((r,t,g))
    return by,known,held


def evaluate(rows,decl,rolefn,source):
    out=[]
    for r,t,g in rows:
        k=declared_result(t,decl)
        if k['signatures'] or k['reason']!='no_complete_parse':out.append(k);continue
        trees,groups,ops,reason=forest(t,rolefn(t))
        out.append({**result(t,trees,reason,source=source,envelope_count=len(trees),group_count=len(groups)),'operations':ops})
    return out


def measures(rows,out):
    m=metrics(rows,out);m['gold_included']=sum(bool(r['gold']) and set(r['gold'])<=set(o['signatures']) for (r,_,_),o in zip(rows,out))
    m['chart_operations_observed']=sum(o.get('operations') or o.get('generator_operations') or 0 for o in out)
    m['critic_operations_observed']=sum(o.get('critic_operations') or 0 for o in out)
    return m


def strata(rows,out):
    indices={}
    for i,(r,t,g) in enumerate(rows):
        for k in {r['stratum'],r['topology']}:
            indices.setdefault(k,[]).append(i)
    return {k:measures([rows[i] for i in ix],[out[i] for i in ix]) for k,ix in sorted(indices.items())}


def modifier_scores(rows,lexicon,policy,known):
    by={}
    for r,t,g in rows:
        for i,k in r['modifiers']:
            w=t[i];pred,source=lexicon.classify(w,policy,MOD_MIN);seen='known' if w in known else 'unseen'
            for key in ('all',seen,seen+'/'+k):
                c=by.setdefault(key,Counter());c['total']+=1;c['correct']+=pred==k;c['abstained']+=pred in ('unmarked','unknown');c['wrong']+=pred not in ('unknown','unmarked',k)
    return {k:{x:v[x] for x in ('total','correct','abstained','wrong')} for k,v in sorted(by.items())}


def stress(rows,preds,decl,critic,minimum):
    allc={};details=[]
    for (r,t,g),p in zip(rows,preds):
        if r['declared_control']:continue
        gold=tuple(r['gold']);sig=tuple(p['signatures']);v={}
        if gold:v['gold',gold]=True
        if len(gold)>1:
            for s in gold:v['blind_removed',tuple(x for x in gold if x!=s)]=False
        if sig and set(sig)!=set(gold):v['wrong_natural',sig]=False
        for (kind,ss),label in sorted(v.items()):
            ok,n,_,_=compare_forest(t,decl,ss,critic,minimum);k='positive' if label else 'negative'
            for group in ('all',kind):
                c=allc.setdefault(group,Counter());c[k]+=1;c[k+'_accepted']+=ok
            details.append({'id':r['id'],'type':kind,'candidate':list(ss),'label':label,'accepted':ok,'critic_trees':n})
    out={}
    for k,v in sorted(allc.items()):
        d={x:v[x] for x in ('positive','negative','positive_accepted','negative_accepted')}
        for label in ('positive','negative'):d[label+'_rate']=d[label+'_accepted']/d[label] if d[label] else None
        out[k]=d
    return out,details


def checks(m,st,ss,top):
    ge=lambda x,y:x is not None and x>=y
    le=lambda x,y:x is not None and x<=y
    c={'coverage':ge(m['supported_coverage'],.5),'risk':le(m['set_risk'],.1),'ood':le(m['ood_rate'],.1),'false_unique':le(m['false_unique_rate'],.1),
       top:ge(st[top]['supported_coverage'],.5),'stress_positive':ge(ss['all']['positive_rate'],.5),'stress_negative':le(ss['all']['negative_rate'],.1),
       'blind_removed':le(ss.get('blind_removed',{}).get('negative_rate'),.1)}
    for k,v in st.items():
        if k.startswith('foil_'):c[k]=le(v['ood_rate'],.1)
        if k.startswith(('known_','unseen_')) or k in ('intent','ambiguity'):c[k]=ge(v['supported_coverage'],.5)
    return c


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract);gh=_digest(grammar.to_object())
    old=ConstituentProposer.from_object(load(OLD));assert old.grammar_sha256==gh
    rows,known,held=load_rows();print('corpus validated', {k:len(v) for k,v in rows.items()},flush=True)
    lex=ModifierLexicon.fit(rows['gen_train']);assert set(w for w,_,_ in lex.entries)==set(known)
    gen=fit_table(rows['gen_train'],lambda w,r:functional_key(w,r,lex,'exact',MOD_MIN),'invariant')
    critic=fit_table(rows['guard_train'],literal_key,'literal')
    report={'schema':1,'experiment':'E-029','targets':TARGETS,'corpus_sha256':_digest(load(DATA)),'frozen_E028_sha256':_digest(old.to_object()),
            'grammar_sha256':gh,'splits':{k:len(v) for k,v in rows.items()},'parameters':{'modifier_minimum':MOD_MIN,'generator_keys':len(gen.entries),'critic_keys':len(critic.entries),'modifier_entries':len(lex.entries)},'validation':{}}
    # Select each policy and role threshold from its own validation partition.
    candidates=[]
    for policy in POLICIES:
        grid=[]
        for n in MINIMA:
            pred=evaluate(rows['gen_validation'],decl,lambda t:functional_roles(t,decl,gen,lex,policy,n,MOD_MIN),policy);m=measures(rows['gen_validation'],pred)
            grid.append({'minimum':n,'metrics':m})
        chosen=max(grid,key=lambda x:(x['metrics']['supported_exact'],-x['metrics']['wrong_set'],-x['metrics']['ood_accept'],x['minimum']))
        candidates.append((policy,chosen));report['validation'][policy]={'grid':grid,'selected':chosen['minimum'],'modifier_scores':modifier_scores(rows['gen_validation'],lex,policy,known)}
    policy,gsel=max(candidates,key=lambda x:(x[1]['metrics']['supported_exact'],-x[1]['metrics']['wrong_set'],-x[1]['metrics']['ood_accept'],x[0]=='exact'))
    cg=[]
    for n in MINIMA:
        p=evaluate(rows['guard_validation'],decl,lambda t:literal_roles(t,decl,critic,n),'critic');cg.append({'minimum':n,'metrics':measures(rows['guard_validation'],p)})
    cs=max(cg,key=lambda x:(x['metrics']['supported_exact'],-x['metrics']['wrong_set'],-x['metrics']['ood_accept'],x['minimum']))
    report['validation']['critic']={'grid':cg,'selected':cs['minimum']};report['validation']['policy']=policy
    ck=FunctionalScopeProposer(lex,gen,critic,policy,gsel['minimum'],MOD_MIN,cs['minimum'],gh)
    report['checkpoint_sha256']=write_or_verify(OUT,ck.to_object(),a.write_report)
    def pipeline(rows):return [ck.propose(grammar,contract,r['text']) for r,_,_ in rows]
    def generator(rows,policy,n):return evaluate(rows,decl,lambda t:functional_roles(t,decl,gen,lex,policy,n,MOD_MIN),policy)
    cal=rows['calibration'];pp=pipeline(cal);ss,_=stress(cal,generator(cal,policy,ck.minimum),decl,critic,ck.critic_minimum)
    m=measures(cal,pp);st=strata(cal,pp);ch=checks(m,st,ss,'challenge');report['calibration']={'metrics':m,'strata':st,'stress':ss,'checks':ch,'pass':all(ch.values())}
    print('policy frozen',policy,ck.minimum,ck.critic_minimum,'calibration',ch,flush=True)
    # No adjustments beyond this point. Evaluate the held-out test once.
    test=rows['test'];pred={'declared':[declared_result(t,decl) for _,t,_ in test], 'oracle':[chart_result(t,g) for _,t,g in test],
            'E028':[old.propose(grammar,contract,r['text']) for r,_,_ in test], 'critic_only':evaluate(test,decl,lambda t:literal_roles(t,decl,critic,ck.critic_minimum),'critic')}
    for pol,g in candidates:pred[pol]=generator(test,pol,g['minimum'])
    pred['consensus']=pipeline(test);mm={k:measures(test,v) for k,v in pred.items()};st={k:strata(test,v) for k,v in pred.items()}
    ss,details=stress(test,pred[policy],decl,critic,ck.critic_minimum);ch=checks(mm['consensus'],st['consensus'],ss,'novel')
    samples={}
    for (r,t,g),p in zip(test,pred['consensus']):samples.setdefault((p['status'],p['source'],p['reason']),(r,p))
    cli=[]
    for r,p in samples.values():
        q=subprocess.run([sys.executable,'-m','athenas_zero','functional-scope-set','--grammar',str(GRAMMAR),'--contract',str(CONTRACT),'--checkpoint',str(OUT),'--text',r['text']],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
        obj=json.loads(q.stdout);ok=q.returncode==(0 if p['status']=='proposed' else 4) and all(obj.get(k)==v for k,v in p.items()) and not {'state','trace','initial','terminal'}&obj.keys()
        cli.append({'id':r['id'],'pass':ok})
    if not all(c['pass'] for c in cli):raise ValueError('CLI mismatch')
    report['test']={'metrics':mm,'strata':st,'modifier_scores':{p:modifier_scores(test,lex,p,known) for p in POLICIES},'stress':ss,'checks':ch,'cli':cli}
    report['target_pass']=report['calibration']['pass'] and all(ch.values())
    cases={'schema':1,'experiment':'E-029','test':[{'id':r['id'],'text':r['text'],'stratum':r['stratum'],'topology':r['topology'],'gold':r['gold'],
           'predictions':{k:v[i]['signatures'] for k,v in pred.items()},'modifier_evidence':pred['consensus'][i]['modifier_evidence']} for i,(r,t,g) in enumerate(test)],'stress':details}
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print('test',json.dumps({k:{x:v[x] for x in ('supported_exact','ood_accept','wrong_set','any_candidate')} for k,v in mm.items()}),flush=True);print('test checks',ch,'target_pass',report['target_pass'],'CLI',len(cli),flush=True)
if __name__=='__main__':main()
