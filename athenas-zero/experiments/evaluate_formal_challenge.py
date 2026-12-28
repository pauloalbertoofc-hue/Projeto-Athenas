"""Frozen E-030/E-031 and E-032 ablations on paired challenge episodes."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
from athenas_zero import OperatorGrammar,TemporalContract
from athenas_zero.contextual_function import ContextualFunctionProposer
from athenas_zero.provenance import propose as provenance,EMPTY
from athenas_zero.formal_challenge import propose,MODES
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
from evaluate_provenance import metrics,gate,TARGETS
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/formal_challenge_pt_v1/cases.json';MODEL=ROOT/'models/contextual_function_pt_v1/contextual_function_v1.json'
OUT=ROOT/'experiments/results/formal_challenge_v1.json';DETAIL=ROOT/'experiments/results/formal_challenge_cases_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json';CONTRACT=ROOT/'examples/temporal/contract.json'
POLICIES=('no_evidence','provenance',*MODES)
def load(path):return json.loads(path.read_text())
def predict(model,g,c,r,v,policy):
    if policy=='no_evidence':return model.propose(g,c,r['text'],EMPTY)
    if policy=='provenance':return provenance(model,g,c,r['text'],v['packet'],v['registry'],v['pin'])
    try:return propose(model,g,c,r['text'],v['packet'],v['registry'],v['pin'],r['reference'],r['reference_pin'],policy)
    except ValueError as ex:
        expected={'tampered_pin':'Reference pin mismatch','wrong_target':'Reference target mismatch'}.get(r['condition'])
        if expected!=str(ex):raise
        return {'signatures':[],'status':'input_error','reason':str(ex),'formal_challenge':{'status':'input_error','checks':[],'verified_challenged_functions':False,'reference_truth_verified':False,'event_truth_verified':False,'tree_verified':False}}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    data=load(DATA);model=ContextualFunctionProposer.from_object(load(MODEL));g=OperatorGrammar.from_object(load(GRAMMAR));c=TemporalContract.from_object(load(CONTRACT))
    frozen_provenance=(ROOT/'src/athenas_zero/provenance.py').read_bytes()
    from hashlib import sha256
    report={'schema':1,'experiment':'E-032','frozen_E030_sha256':_digest(model.to_object()),'frozen_E031_source_sha256':sha256(frozen_provenance).hexdigest(),'corpus_sha256':_digest(data),'targets':TARGETS,'splits':{}}
    cases=[];examples={};text_splits={};groups={};words=defaultdict(set)
    for split in data['splits']:
        rows=[r for r in data['rows'] if r['split']==split];assert len({r['id'] for r in rows})==len(rows)
        for r in rows:
            assert text_splits.setdefault(r['text'],split)==split and groups.setdefault(r['group'],split)==split
            words[split]|={w for w,k in r['claims']}
        preds={p:[predict(model,g,c,r,data['bank'][r['bank']],p) for r in rows] for p in POLICIES}
        by=defaultdict(list)
        for i,r in enumerate(rows):by[r['condition']].append(i)
        mm={p:metrics(rows,v) for p,v in preds.items()}
        st={p:{k:metrics([rows[i] for i in ix],[v[i] for i in ix]) for k,ix in sorted(by.items())} for p,v in preds.items()}
        checks=gate(mm['exhaustive'],st['exhaustive'])
        epistemic={p:{'reported_finite_verified':sum(q['formal_challenge']['verified_challenged_functions'] for q in preds[p]),
                       'false_reference_verified':sum(q['formal_challenge']['verified_challenged_functions'] for r,q in zip(rows,preds[p]) if r['condition']=='false_reference'),
                       'unverified_accepted':sum(bool(q['signatures']) and not q['formal_challenge']['verified_challenged_functions'] for q in preds[p])} for p in MODES}
        report['splits'][split]={'rows':len(rows),'groups':len({r['group'] for r in rows}),'unique_targets':len({r['text'] for r in rows}),'metrics':mm,'conditions':st,'epistemic':epistemic,'checks':checks,'pass':all(checks.values())}
        print(split,{p:(v['exact'],v['false_accept']) for p,v in mm.items()},'failed',[k for k,v in checks.items() if not v],flush=True)
        for i,r in enumerate(rows):
            p=preds['exhaustive'][i]
            cases.append({'id':r['id'],'split':split,'condition':r['condition'],'text':r['text'],'gold':r['gold'],'structural_gold':r['structural_gold'],'latent_masks':r['latent_masks'],'predictions':{k:v[i]['signatures'] for k,v in preds.items()},'reason':p['reason'],'formal_challenge':p['formal_challenge']})
            if split=='test':examples.setdefault((p['status'],p['reason'],p['formal_challenge']['status'],tuple(q['status'] for q in p['formal_challenge']['checks'])),(r,p))
    assert not words['calibration']&words['test']
    cli=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);ep=tmp/'evidence';rp=tmp/'registry';fp=tmp/'reference'
        for r,p in examples.values():
            v=data['bank'][r['bank']]
            for f,o in [(ep,v['packet']),(rp,v['registry']),(fp,r['reference'])]:f.write_text(json.dumps(o,ensure_ascii=False))
            q=subprocess.run([sys.executable,'-m','athenas_zero','formal-challenge-set','--grammar',str(GRAMMAR),'--contract',str(CONTRACT),'--checkpoint',str(MODEL),'--text',r['text'],'--evidence',str(ep),'--registry',str(rp),'--registry-sha256',v['pin'],'--reference',str(fp),'--reference-sha256',r['reference_pin']],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
            ok=(q.returncode==2 and not q.stdout and p['reason'] in q.stderr) if p['status']=='input_error' else q.returncode==(0 if p['status']=='proposed' else 4) and all(json.loads(q.stdout).get(k)==v for k,v in p.items()) and not {'state','trace','initial','terminal'}&json.loads(q.stdout).keys()
            cli.append({'id':r['id'],'pass':ok})
    assert all(x['pass'] for x in cli)
    report['cli']=cli;report['target_pass']=all(v['pass'] for v in report['splits'].values())
    write_or_verify(OUT,report,a.write_report);write_or_verify(DETAIL,{'schema':1,'experiment':'E-032','cases':cases},a.write_report)
    print('CLI',len(cli),'target_pass',report['target_pass'],flush=True)
if __name__=='__main__':main()
