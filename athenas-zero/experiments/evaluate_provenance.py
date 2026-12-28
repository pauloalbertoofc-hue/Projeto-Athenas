"""E-031 frozen E-030, counterfactual provenance ablations and two held-out splits."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
from athenas_zero import OperatorGrammar,TemporalContract
from athenas_zero.contextual_function import ContextualFunctionProposer
from athenas_zero.provenance import propose,plain_evidence,EMPTY,MODES
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/provenance_pt_v1/cases.json';OUT=ROOT/'experiments/results/provenance_v1.json';DETAIL=ROOT/'experiments/results/provenance_cases_v1.json'
MODEL=ROOT/'models/contextual_function_pt_v1/contextual_function_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json';CONTRACT=ROOT/'examples/temporal/contract.json'
POLICIES=('no_evidence','content',*MODES)
TARGETS={'coverage_min':.9,'positive_condition_min':.9,'risk_max':.1,'refusal_max':.1,'each_negative_condition_max':.1,'false_unique_max':0}
def load(path):return json.loads(path.read_text())
def predict(model,g,c,r,v,policy):
    if policy in ('no_evidence','content'):
        return model.propose(g,c,r['text'],EMPTY if policy=='no_evidence' else plain_evidence(v['packet']))
    try:return propose(model,g,c,r['text'],v['packet'],v['registry'],v['pin'],policy)
    except ValueError as ex:
        if r['condition']!='pin_mismatch' or str(ex)!='Registry pin mismatch':raise
        return {'signatures':[],'status':'input_error','reason':str(ex),'provenance':{'passed':False,'issues':[{'reason':'registry_pin_mismatch'}],'truth_verified':False}}

def metrics(rows,output):
    n=sum(bool(r['gold']) for r in rows);m=len(rows)-n
    exact=wrong=bad=accepted=ambig=unique=0
    for r,p in zip(rows,output):
        gold=set(r['gold']);s=set(p['signatures']);accepted+=bool(s)
        if gold:
            exact+=s==gold;wrong+=bool(s) and s!=gold;ambig+=len(gold)>1;unique+=len(gold)>1 and len(s)==1
        else:bad+=bool(s)
    return {'positive':n,'negative':m,'exact':exact,'wrong_set':wrong,'false_accept':bad,'accepted':accepted,'ambiguous':ambig,'false_unique':unique,
            'coverage':exact/n if n else None,'false_accept_rate':bad/m if m else None,'risk':(wrong+bad)/accepted if accepted else None}

def gate(m,st):
    return {'coverage':m['coverage']>=.9,'risk':m['risk'] is not None and m['risk']<=.1,'refusal':m['false_accept_rate']<=.1,'false_unique':m['false_unique']==0,
            **{k:(v['coverage']>=.9 if v['positive'] else v['false_accept_rate']<=.1) for k,v in st.items()}}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    d=load(DATA);model=ContextualFunctionProposer.from_object(load(MODEL));g=OperatorGrammar.from_object(load(GRAMMAR));c=TemporalContract.from_object(load(CONTRACT))
    report={'schema':1,'experiment':'E-031','frozen_E030_sha256':_digest(model.to_object()),'corpus_sha256':_digest(d),'targets':TARGETS,'splits':{}}
    cases=[];examples={};split_words=defaultdict(set);split_text={};groups={}
    for split in d['splits']:
        rows=[r for r in d['rows'] if r['split']==split];assert len({r['id'] for r in rows})==len(rows)
        for r in rows:
            assert split_text.setdefault(r['text'],split)==split and groups.setdefault(r['group'],split)==split
            if r['word']:split_words[split].add(r['word'])
        preds={p:[predict(model,g,c,r,d['bank'][r['id']],p) for r in rows] for p in POLICIES}
        by=defaultdict(list)
        for i,r in enumerate(rows):by[r['condition']].append(i)
        mm={p:metrics(rows,v) for p,v in preds.items()}
        st={p:{k:metrics([rows[i] for i in ix],[v[i] for i in ix]) for k,ix in sorted(by.items())} for p,v in preds.items()}
        checks=gate(mm['independent'],st['independent'])
        report['splits'][split]={'rows':len(rows),'groups':len({r['group'] for r in rows}),'unique_targets':len({r['text'] for r in rows}),'metrics':mm,'conditions':st,'checks':checks,'pass':all(checks.values())}
        print(split,{p:(v['exact'],v['false_accept']) for p,v in mm.items()},'failed',[k for k,v in checks.items() if not v],flush=True)
        for i,r in enumerate(rows):
            p=preds['independent'][i]
            cases.append({'id':r['id'],'split':split,'condition':r['condition'],'text':r['text'],'gold':r['gold'],'structural_gold':r['structural_gold'],'predictions':{k:v[i]['signatures'] for k,v in preds.items()},'reason':p['reason'],'audit':p['provenance']})
            if split=='test':examples.setdefault((p['status'],p['reason'],tuple(sorted({q['reason'] for q in p['provenance']['issues']}))),(r,p))
    assert not split_words['calibration']&split_words['test']
    cli=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for r,p in examples.values():
            v=d['bank'][r['id']];ep=tmp/'evidence.json';rp=tmp/'registry.json';ep.write_text(json.dumps(v['packet'],ensure_ascii=False));rp.write_text(json.dumps(v['registry'],ensure_ascii=False))
            q=subprocess.run([sys.executable,'-m','athenas_zero','provenance-function-set','--grammar',str(GRAMMAR),'--contract',str(CONTRACT),'--checkpoint',str(MODEL),'--text',r['text'],'--evidence',str(ep),'--registry',str(rp),'--registry-sha256',v['pin']],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
            ok=(q.returncode==2 and not q.stdout and 'Registry pin mismatch' in q.stderr) if p['status']=='input_error' else q.returncode==(0 if p['status']=='proposed' else 4) and all(json.loads(q.stdout).get(k)==v for k,v in p.items()) and not {'state','trace','initial','terminal'}&json.loads(q.stdout).keys()
            cli.append({'id':r['id'],'pass':ok})
    assert all(x['pass'] for x in cli)
    report['cli']=cli;report['target_pass']=all(v['pass'] for v in report['splits'].values())
    write_or_verify(OUT,report,a.write_report);write_or_verify(DETAIL,{'schema':1,'experiment':'E-031','cases':cases},a.write_report)
    print('CLI',len(cli),'target_pass',report['target_pass'],flush=True)
if __name__=='__main__':main()
