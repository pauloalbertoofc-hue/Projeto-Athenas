"""E-028: deterministic supervised constituent licenses and forest agreement.

Fit/validation/calibration use disjoint authored families. Test is evaluated only
once thresholds are frozen. No external model, network, or state execution.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from athenas_zero import OperatorGrammar, TemporalContract, flat_tokens
from athenas_zero.constituent_scope import LicenseTable, ConstituentProposer, forest, critique, MODES
from athenas_zero.factor_scope import FactorScopeProposer, factor_cache, factor_roles
from athenas_zero.implicit_scope import ROLES, MAX_SPAN, valid_role, chart_result, declared_roles
from athenas_zero.structured_scope import declared_result, result
from athenas_zero.portuguese import _digest
from train_implicit_scope import metrics, load, feasible
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/constituent_scope_pt_v1/sentences.json'
OLD=ROOT/'models/factor_scope_pt_v1/factor_scope_v1.json'
OUT=ROOT/'models/constituent_scope_pt_v1/constituent_scope_v1.json'
REPORT=ROOT/'experiments/results/constituent_scope_v1.json'
CASES=ROOT/'experiments/results/constituent_scope_cases_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json'; CONTRACT=ROOT/'examples/temporal/contract.json'
SPLITS=('gen_train','guard_train','gen_validation','guard_validation','calibration','test')
MINIMA=(1,2,3,4)
TARGETS={'coverage_min':.5,'novel_coverage_min':.5,'intent_each_count_min':.5,
         'risk_max':.1,'ood_max':.1,'each_foil_max':.1,'false_unique_max':.1,
         'stress_positive_min':.5,'stress_negative_max':.1,'blind_removed_max':.1}


def load_rows():
    by={s:[] for s in SPLITS}; seen=set(); ids=set(); owners={}; forms={}
    for r in load(DATA)['rows']:
        s=r['split']; t=flat_tokens(r['text'])
        if t in seen or r['id'] in ids or owners.setdefault(r['group'],s)!=s:
            raise ValueError('Sentence/group leakage')
        seen.add(t);ids.add(r['id']);g={}
        if (r['topology']=='novel' and s!='test') or (r['topology']=='challenge' and s!='calibration'):
            raise ValueError('Topology leakage')
        for i,j,k in r['roles']:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or not valid_role(t[i:j],k):
                raise ValueError('Invalid annotation')
            w=t[i:j]
            if not r['declared_control'] and (k=='event' or any(x.endswith('mente') for x in w)):
                if forms.setdefault(w,s)!=s:raise ValueError('Surface leakage')
            g.setdefault((i,j),set()).add(k)
        g={ij:tuple(k for k in ROLES if k in rs) for ij,rs in g.items()}
        if chart_result(t,g)['signatures']!=r['gold']:raise ValueError('Gold/chart mismatch '+r['id'])
        by[s].append((r,t,g))
    for s,rows in by.items():
        assert set(r['modifier_count'] for r,_,_ in rows if not r['declared_control'])=={0,1,2}
        assert all(len({r['group'] for r,_,_ in rows if r['modifier_count']==k})==4 for k in range(3))
    return by


def gen_eval(rows, declared, table, minimum):
    out=[]; roles=[]
    for r,t,g in rows:
        known=declared_result(t,declared)
        rr=table.roles(t,declared,minimum); roles.append(rr)
        if known['signatures'] or known['reason']!='no_complete_parse':
            out.append({**known,'operations':None});continue
        trees,groups,ops,why=forest(t,rr)
        out.append({**result(t,trees,why,source=table.mode,envelope_count=len(trees),group_count=len(groups)), 'operations':ops})
    return out,roles


def measures(rows,out):
    m=metrics(rows,out)
    m['gold_included']=sum(bool(r['gold']) and set(r['gold'])<=set(o['signatures']) for (r,_,_),o in zip(rows,out))
    m['operations_total']=sum(o.get('operations') or o.get('generator_operations') or 0 for o in out)
    m['critic_operations_total']=sum(o.get('critic_operations') or 0 for o in out)
    return m


def strata(rows,out):
    keys={r['topology'] for r,_,_ in rows}
    ix={k:[i for i,(r,_,_) in enumerate(rows) if r['topology']==k] for k in sorted(keys)}
    for n in range(3):
        ix['modifier_'+str(n)]=[i for i,(r,_,_) in enumerate(rows) if r['gold'] and r['modifier_count']==n]
        ix['intent_'+str(n)]=[i for i,(r,_,g) in enumerate(rows) if r['gold'] and r['modifier_count']==n and
             ('intent' in r['id'] or any('intend' in v for v in g.values()))]
    return {k:measures([rows[i] for i in ids],[out[i] for i in ids]) for k,ids in ix.items() if ids}


def role_recall(rows,predictions):
    by={}
    for (r,t,g),p in zip(rows,predictions):
        if r['declared_control'] or not r['gold']:continue
        for ij,ks in g.items():
            for k in ks:
                key=f'{k}/modifiers_{r["modifier_count"]}'
                hit=k in p.get(ij,())
                for group in ('all',k,key):
                    c=by.setdefault(group,Counter());c['total']+=1;c['hit']+=hit
    return {k:{**v,'recall':v['hit']/v['total']} for k,v in sorted(by.items())}


def run_model(rows,ck,grammar,contract):
    return [ck.propose(grammar,contract,r['text']) for r,_,_ in rows]


def stress(rows, proposals, decl, critic, minimum):
    # Gold is used only here to label independently constructed challenge sets.
    # The critic receives original text, candidate signatures and its own table.
    counts={};samples=[]
    for (r,t,g),p in zip(rows,proposals):
        if r['declared_control']:continue
        gs=tuple(r['gold']); cs=tuple(p['signatures']); variants={}
        def add(kind,candidate):
            candidate=tuple(sorted(candidate))
            if candidate:variants.setdefault((kind,candidate),set(candidate)==set(gs))
        if gs:
            add('complete_gold',gs)
            if len(gs)>1:
                for sig in gs:add('blind_removed',[s for s in gs if s!=sig])
        if cs and set(cs)!=set(gs):add('natural_wrong',cs)
        if gs and cs:
            for sig in set(cs)-set(gs):add('added',gs+(sig,))
        for (k,candidate),label in sorted(variants.items()):
            allowed,n,_,_=critique(t,decl,candidate,critic,minimum)
            label_name='positive' if label else 'negative'
            for group in ('all',k):
                c=counts.setdefault(group,Counter());c[label_name]+=1;c[label_name+'_accepted']+=allowed
            samples.append({'id':r['id'],'kind':k,'label':label,'accepted':allowed,'candidate':list(candidate),'critic_trees':n})
    out={}
    for k,v in sorted(counts.items()):
        d={f'{l}{s}':v[f'{l}{s}'] for l in ('positive','negative') for s in ('','_accepted')}
        for l in ('positive','negative'):d[l+'_rate']=d[l+'_accepted']/d[l] if d[l] else None
        out[k]=d
    return out,samples


def gate_checks(m,st,ss,*,test=False):
    def le(x,y):return x is not None and x<=y
    def ge(x,y):return x is not None and x>=y
    c={'coverage':ge(m['supported_coverage'],TARGETS['coverage_min']),
       'risk':le(m['set_risk'],TARGETS['risk_max']), 'ood':le(m['ood_rate'],TARGETS['ood_max']),
       'false_unique':le(m['false_unique_rate'],TARGETS['false_unique_max']),
       'novel' if test else 'challenge':ge(st['novel' if test else 'challenge']['supported_coverage'],TARGETS['novel_coverage_min']),
       'stress_positive':ge(ss.get('all',{}).get('positive_rate'),TARGETS['stress_positive_min']),
       'stress_negative':le(ss.get('all',{}).get('negative_rate'),TARGETS['stress_negative_max']),
       'blind_removed':le(ss.get('blind_removed',{}).get('negative_rate'),TARGETS['blind_removed_max'])}
    for k in range(3):c[f'intent_{k}']=ge(st.get(f'intent_{k}',{}).get('supported_coverage'),TARGETS['intent_each_count_min'])
    for k,v in st.items():
        if k.startswith('foil_'):c[k]=le(v['ood_rate'],TARGETS['each_foil_max'])
    return c


def select(table,rows,declared):
    trials=[]
    for minimum in MINIMA:
        p,_=gen_eval(rows,declared,table,minimum);m=measures(rows,p)
        trials.append({'minimum':minimum,'metrics':m})
    chosen=max(trials,key=lambda x:(x['metrics']['supported_exact'],-x['metrics']['wrong_set'],
                                  -x['metrics']['ood_accept'],x['minimum']))
    return chosen['minimum'],trials


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT))
    declared=declared_roles(grammar,contract);gh=_digest(grammar.to_object())
    old=FactorScopeProposer.from_object(load(OLD));assert old.grammar_sha256==gh
    rows=load_rows();print('validated', {s:len(v) for s,v in rows.items()},flush=True)
    report={'schema':1,'experiment':'E-028','corpus_sha256':_digest(load(DATA)),
            'frozen_E027_sha256':_digest(old.to_object()),'grammar_sha256':gh,
            'targets':TARGETS,'splits':{s:len(v) for s,v in rows.items()},'validation':{},'calibration':{}}
    tables={};minimums={}
    for mode in MODES:
        g=LicenseTable.fit(rows['gen_train'],mode);tables[mode]=g
        mi,tr=select(g,rows['gen_validation'],declared);minimums[mode]=mi
        report['validation'][mode]={'entries':len(g.entries),'selected':mi,'grid':tr}
    critic=LicenseTable.fit(rows['guard_train'],'invariant')
    cm,ct=select(critic,rows['guard_validation'],declared)
    report['validation']['critic']={'entries':len(critic.entries),'selected':cm,'grid':ct}
    ck=ConstituentProposer(tables['invariant'],minimums['invariant'],critic,cm,gh)
    p,_=gen_eval(rows['calibration'],declared,ck.generator,ck.minimum)
    cp=run_model(rows['calibration'],ck,grammar,contract)
    ss,_=stress(rows['calibration'],p,declared,critic,cm)
    m=measures(rows['calibration'],cp);sts=strata(rows['calibration'],cp)
    checks=gate_checks(m,sts,ss)
    report['calibration']={'metrics':m,'strata':sts,'stress':ss,'checks':checks,'pass':all(checks.values())}
    report['checkpoint_sha256']=write_or_verify(OUT,ck.to_object(),a.write_report)
    print('policy frozen',minimums,cm,'calibration checks',checks,flush=True)
    # No further changes to weights, thresholds, grammar or corpus from here.
    test=rows['test']; preds={}; rrs={}
    for mode,g in tables.items():preds[mode],rrs[mode]=gen_eval(test,declared,g,minimums[mode])
    preds['consensus']=run_model(test,ck,grammar,contract)
    preds['declared']=[declared_result(t,declared) for _,t,_ in test]
    preds['oracle']=[chart_result(t,g) for _,t,g in test]
    preds['E027']=[];rrs['E027']=[]
    for r,t,g in test:
        preds['E027'].append(old.propose(grammar,contract,r['text']))
        c=factor_cache(t,declared,old.role_model,old.gate)
        rrs['E027'].append(factor_roles(t,c,old.role_threshold,old.gate.threshold,'factor'))
    print('frozen E027 evaluated',flush=True)
    # Matched ablations with equal minimum=1 to distinguish support selection.
    matched={mode:measures(test,gen_eval(test,declared,g,1)[0]) for mode,g in tables.items()}
    mm={k:measures(test,v) for k,v in preds.items()};st={k:strata(test,v) for k,v in preds.items()}
    ss,stress_cases=stress(test,preds['invariant'],declared,critic,cm)
    checks=gate_checks(mm['consensus'],st['consensus'],ss,test=True)
    examples={}
    for (r,t,g),o in zip(test,preds['consensus']):examples.setdefault((o['status'],o['source'],o['reason']), (r,o))
    cli=[]
    for r,o in examples.values():
        proc=subprocess.run([sys.executable,'-m','athenas_zero','constituent-scope-set','--grammar',str(GRAMMAR),
             '--contract',str(CONTRACT),'--checkpoint',str(OUT),'--text',r['text']],
             env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True,check=False)
        obj=json.loads(proc.stdout)
        ok=proc.returncode==(0 if o['status']=='proposed' else 4) and all(obj.get(k)==v for k,v in o.items()) and not {'state','trace','initial','terminal'}&obj.keys()
        cli.append({'id':r['id'],'pass':ok})
    if not all(c['pass'] for c in cli):raise ValueError('CLI mismatch')
    report['test']={'metrics':mm,'strata':st,'role_recall':{k:role_recall(test,v) for k,v in rrs.items()},
                    'matched_minimum_1':matched,'stress':ss,'checks':checks,'cli':cli}
    report['target_pass']=report['calibration']['pass'] and all(checks.values())
    cases={'schema':1,'experiment':'E-028','test':[{'id':r['id'],'topology':r['topology'],'text':r['text'],'gold':r['gold'],
             'predictions':{k:v[i]['signatures'] for k,v in preds.items()}} for i,(r,t,g) in enumerate(test)],'stress':stress_cases}
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print('test',json.dumps({k:{x:v[x] for x in ('supported_exact','wrong_set','ood_accept','any_candidate')} for k,v in mm.items()}),flush=True)
    print('test checks',checks, 'target_pass',report['target_pass'], 'CLI',len(cli),flush=True)

if __name__=='__main__':main()
