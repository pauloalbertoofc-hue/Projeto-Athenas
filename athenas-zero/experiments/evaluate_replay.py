"""E-033, frozen E-032 then independent circuit execution and reconciliation."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
from athenas_zero import OperatorGrammar,TemporalContract
from athenas_zero.contextual_function import ContextualFunctionProposer
from athenas_zero.provenance import EMPTY
from athenas_zero.formal_challenge import propose as challenge
from athenas_zero.replay import propose,MODES
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
from evaluate_provenance import metrics,gate,TARGETS
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/replay_pt_v1/cases.json';MODEL=ROOT/'models/contextual_function_pt_v1/contextual_function_v1.json'
OUT=ROOT/'experiments/results/replay_v1.json';DETAIL=ROOT/'experiments/results/replay_cases_v1.json'
GRAMMAR=ROOT/'examples/operators/grammar.json';CONTRACT=ROOT/'examples/temporal/contract.json'
POLICIES=('no_evidence','E032',*MODES)
ERRORS={'reference_pin':'Reference pin mismatch','reference_target':'Reference target mismatch','program_pin':'Program pin mismatch','program_target':'Program target mismatch'}
def load(path):return json.loads(path.read_text())
def predict(model,g,c,r,v,policy):
    if policy=='no_evidence':return model.propose(g,c,r['text'],EMPTY)
    common=(model,g,c,r['text'],v['packet'],v['registry'],v['pin'],r['reference'],r['reference_pin'])
    try:
        if policy=='E032':return challenge(*common)
        return propose(*common,r['program'],r['program_pin'],policy)
    except ValueError as ex:
        if ERRORS.get(r['condition'])!=str(ex) or (policy=='E032' and not r['condition'].startswith('reference')):raise
        return {'signatures':[],'status':'input_error','reason':str(ex),'replay':{'status':'input_error','checks':[],'missing_circuits':[],'verified_reproduced_functions':False,'program_grounding_verified':False}}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    data=load(DATA);model=ContextualFunctionProposer.from_object(load(MODEL));g=OperatorGrammar.from_object(load(GRAMMAR));c=TemporalContract.from_object(load(CONTRACT))
    report={'schema':1,'experiment':'E-033','frozen_E030_sha256':_digest(model.to_object()),'frozen_E031_source_sha256':sha256((ROOT/'src/athenas_zero/provenance.py').read_bytes()).hexdigest(),'frozen_E032_source_sha256':sha256((ROOT/'src/athenas_zero/formal_challenge.py').read_bytes()).hexdigest(),'corpus_sha256':_digest(data),'targets':TARGETS,'splits':{}}
    cases=[];examples={};text_splits={};groups={};words=defaultdict(set)
    for split in data['splits']:
        rows=[r for r in data['rows'] if r['split']==split];byid={r['id']:r for r in rows};assert len(byid)==len(rows)
        for r in rows:
            assert text_splits.setdefault(r['text'],split)==split and groups.setdefault(r['group'],split)==split
            words[split]|={w for w,k in r['claims']}
        # Constructive impossibility witness: identical runtime inputs but opposite
        # operational gold when the latent reference model is false.
        indistinguishable=0
        for r in rows:
            if r['condition']=='coherent_false':
                other=byid[r['id'].removesuffix('coherent_false')+'full']
                assert all(r[k]==other[k] for k in ('text','bank','reference','reference_pin','program','program_pin'))
                assert r['latent_masks']!=other['latent_masks'] and not r['gold'] and other['gold'];indistinguishable+=1
        preds={p:[predict(model,g,c,r,data['bank'][r['bank']],p) for r in rows] for p in POLICIES}
        by=defaultdict(list)
        for i,r in enumerate(rows):by[r['condition']].append(i)
        mm={p:metrics(rows,v) for p,v in preds.items()}
        st={p:{k:metrics([rows[i] for i in ix],[v[i] for i in ix]) for k,ix in sorted(by.items())} for p,v in preds.items()}
        checks=gate(mm['reconcile'],st['reconcile'])
        epistemic={p:{'reproduced_verified':sum(q['replay']['verified_reproduced_functions'] for q in preds[p]),
                       'coherent_false_verified':sum(q['replay']['verified_reproduced_functions'] for r,q in zip(rows,preds[p]) if r['condition']=='coherent_false'),
                       'unverified_accepted':sum(bool(q['signatures']) and not q['replay']['verified_reproduced_functions'] for q in preds[p])} for p in MODES}
        report['splits'][split]={'rows':len(rows),'groups':len({r['group'] for r in rows}),'unique_targets':len({r['text'] for r in rows}),'indistinguishable_pairs':indistinguishable,'metrics':mm,'conditions':st,'epistemic':epistemic,'checks':checks,'pass':all(checks.values())}
        print(split,{p:(v['exact'],v['false_accept']) for p,v in mm.items()},'failed',[k for k,v in checks.items() if not v],flush=True)
        for i,r in enumerate(rows):
            p=preds['reconcile'][i]
            cases.append({'id':r['id'],'split':split,'condition':r['condition'],'text':r['text'],'gold':r['gold'],'structural_gold':r['structural_gold'],'latent_masks':r['latent_masks'],'predictions':{k:v[i]['signatures'] for k,v in preds.items()},'reason':p['reason'],'replay':p['replay'],'formal_challenge':p.get('formal_challenge')})
            if split=='test':examples.setdefault((p['status'],p['reason'],p['replay']['status'],bool(p['replay']['missing_circuits']),tuple((q['declared_distinct_inputs'],bool(q['divergences'])) for q in p['replay']['checks'])),(r,p))
    assert not words['calibration']&words['test']
    cli=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);ep=tmp/'evidence';rp=tmp/'registry';fp=tmp/'reference';pp=tmp/'program'
        for r,p in examples.values():
            v=data['bank'][r['bank']]
            for f,o in [(ep,v['packet']),(rp,v['registry']),(fp,r['reference']),(pp,r['program'])]:f.write_text(json.dumps(o,ensure_ascii=False))
            q=subprocess.run([sys.executable,'-m','athenas_zero','replay-function-set','--grammar',str(GRAMMAR),'--contract',str(CONTRACT),'--checkpoint',str(MODEL),'--text',r['text'],'--evidence',str(ep),'--registry',str(rp),'--registry-sha256',v['pin'],'--reference',str(fp),'--reference-sha256',r['reference_pin'],'--program',str(pp),'--program-sha256',r['program_pin']],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
            ok=(q.returncode==2 and not q.stdout and p['reason'] in q.stderr) if p['status']=='input_error' else q.returncode==(0 if p['status']=='proposed' else 4) and all(json.loads(q.stdout).get(k)==v for k,v in p.items()) and not {'state','trace','initial','terminal'}&json.loads(q.stdout).keys()
            cli.append({'id':r['id'],'pass':ok})
    assert all(x['pass'] for x in cli)
    report['cli']=cli;report['target_pass']=all(v['pass'] for v in report['splits'].values())
    write_or_verify(OUT,report,a.write_report);write_or_verify(DETAIL,{'schema':1,'experiment':'E-033','cases':cases},a.write_report)
    print('CLI',len(cli),'target_pass',report['target_pass'],flush=True)
if __name__=='__main__':main()
