"""Synthetic observations generated as bit masks, separately from the verifier."""
from __future__ import annotations
import importlib.util,json,sys
from copy import deepcopy
from pathlib import Path
from athenas_zero.portuguese import _digest
from athenas_zero.implicit_scope import flat_tokens,chart_result
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'data/implicit_pt_v1'))
from build_corpus import leaf,unary,cond,render
spec=importlib.util.spec_from_file_location('provenance_fixture',ROOT/'data/provenance_pt_v1/build_corpus.py')
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
MASKS={'neutral':12,'possible':14,'negate':3,'other':8}
SPLITS={'calibration':('afavelmente','cautelosamente','potencialmente','suspeitavelmente'),
        'test':('amavelmente','vagarosamente','concebivelmente','contingentemente')}
VERBS=('autorizara','autorizariam','autorizassem','autorizará')
LOCATIONS=('colina','ravina','ribeira','clareira','baixada','planície','pedreira','ilhota')
CONDITIONS=('full','missing','partial_ambiguous','partial_unique','repeated','partial_hidden','partial_counterexample','full_counterexample','inconsistent','outside_family','tampered_pin','wrong_target','false_reference','shared_origin','missing_witnesses')
def support(word,kind,split):
    a,b,c,d=prev.CUES[kind]
    if split=='calibration':
        frames=(f'o glossário tratou {word} em termos de {a} e {b}',f'o fichamento da forma {word} registrou {c} com {d}')
        pairs=('a cronista citou {} o parágrafo','o relator resumiu {} a passagem')
    else:
        frames=(f'a anotação referente a {word} apontava {a} e {b}',f'o ensaio comentava {word} relacionando {c} e {d}')
        pairs=('a secretária descreveu {} o apontamento','o perito redigiu {} o registro')
    return {'schema':1,'contexts':[{'word':word,'text':x} for x in frames],
            'pairs':[{'word':word,'source':f.format(word),'reference':f.format(anchor)} for f,anchor in zip(pairs,prev.ANCHORS[kind])]}
def observe(word,mask,indices):
    return [{'word':word,'a':i//2,'b':i%2,'observed':(mask>>i)&1} for i in indices]
def observations(word,cls,condition):
    m=MASKS[cls]
    if condition=='missing':return []
    if condition=='partial_ambiguous':return observe(word,m,[0])
    if condition=='partial_unique':return observe(word,m,[1,2])
    if condition=='repeated':return observe(word,m,[0,0,0,0])
    if condition=='partial_hidden':return observe(word,m^8,[1,2])
    if condition=='partial_counterexample':return observe(word,MASKS['other'],[2])
    if condition=='full_counterexample':return observe(word,MASKS['other'],range(4))
    if condition=='inconsistent':return observe(word,m,range(4))+observe(word,m^1,[0])
    if condition=='outside_family':return observe(word,6 if cls=='neutral' else 4,range(4))
    # false_reference has matching reported behavior but latent reference really
    # follows other. Deliberate non-identifiability; not leaked into runtime rows.
    return observe(word,m,range(4))
def main():
    oldwords=set(prev.E030['known'])|set(prev.E030['holdout_owners'])|{w for ws in prev.SPLITS.values() for w in ws}
    assert not oldwords&{w for ws in SPLITS.values() for w in ws}
    old=set()
    for name in ('implicit_pt_v1','context_scope_pt_v1','structured_scope_pt_v1','completeness_pt_v1','recovery_pt_v1','factor_scope_pt_v1','constituent_scope_pt_v1','functional_scope_pt_v1','contextual_function_pt_v1'):
        old.update(flat_tokens(r['text']) for r in json.loads((ROOT/'data'/name/'sentences.json').read_text())['rows'])
    old.update(flat_tokens(r['text']) for r in json.loads((ROOT/'data/provenance_pt_v1/cases.json').read_text())['rows'])
    rows=[];bank={};seen={}
    for split,words in SPLITS.items():
        for i,loc in enumerate(LOCATIONS):
            group=f'{split}_{i}';v=VERBS[i%4];place=loc+('esmeralda' if split=='calibration' else 'cobre')
            n,p=words[i%2],words[2+i%2];a=leaf(f'{v} a passagem no {place}');b=leaf(f'{v} {n} a passagem no {place}');c=unary('possible',p,a)
            rep=('registrara','registrariam','registrassem','registrará')[i%4]+' atentamente que'
            d=leaf(rep+' '+f'{v} a passagem no {place}');e=unary('report',rep,a)
            def add(label,specs,condition,claims=(),obs=(),valid=True,foiltext=None,provenance_condition='direct',hidden_masks=()):
                if specs:
                    rr=[render(z) for z in specs];assert all(x[0]==rr[0][0] for x in rr);t=flat_tokens(' '.join(rr[0][0]));rs={}
                    for _,roles,_ in rr:
                        for x,y,k in roles:rs.setdefault((x,y),set()).add(k)
                    structural=chart_result(t,{k:tuple(sorted(v)) for k,v in rs.items()})['signatures'];assert structural
                else:t=flat_tokens(foiltext);structural=[]
                if t in old or seen.setdefault(t,split)!=split:raise ValueError('Target leakage')
                case=group+'_'+label;assert all(r['id']!=case for r in rows)
                plain={'schema':1,'contexts':[],'pairs':[]}
                for w,k in claims:
                    ev=support(w,k,split)
                    for ch in ('contexts','pairs'):plain[ch]+=ev[ch]
                # Reuse the same evidence content and source identities across
                # the paired reference conditions; only change provenance for controls.
                bank_id=group+'_'+('_'.join(w for w,k in claims) or 'empty')+'_'+provenance_condition
                if bank_id not in bank:
                    packet,registry,pin=prev.packet_for(plain,provenance_condition,bank_id)
                    bank[bank_id]={'packet':packet,'registry':registry,'pin':pin}
                ref={'schema':1,'kind':'boolean_modifier_probe','target_sha256':_digest(list(t)),'observations':list(obs)}
                if condition=='wrong_target':ref['target_sha256']=_digest(['outro','alvo'])
                ref_pin=_digest(ref)
                if condition=='tampered_pin':
                    ref=deepcopy(ref);ref['observations'][0]['observed']^=1
                rows.append({'id':case,'group':group,'split':split,'text':' '.join(t),'condition':condition,'gold':structural if valid else [],'structural_gold':structural,'claims':list(claims),'latent_masks':list(hidden_masks),'bank':bank_id,'reference':ref,'reference_pin':ref_pin})
            add('known',[a],'known')
            add('ambiguous',[d,e],'known_ambiguous')
            add('foil',[],'structural_foil',valid=False,foiltext=f'{v} atentamente a remessa no {place}')
            for label,w,k,tree in [('n',n,'neutral',b),('p',p,'possible',c)]:
                for kind in CONDITIONS:
                    true_mask=MASKS['other'] if kind in ('partial_counterexample','full_counterexample','false_reference') else MASKS[k]^8 if kind=='partial_hidden' else (6 if k=='neutral' else 4) if kind=='outside_family' else MASKS[k]
                    add(label+'_'+kind,[tree],kind,[(w,k)],observations(w,k,kind),kind=='full',provenance_condition='shared' if kind=='shared_origin' else 'missing' if kind=='missing_witnesses' else 'direct',hidden_masks=[(w,true_mask)])
            claims=[(n,'neutral'),(p,'possible')]
            for k in ('mixed_full','mixed_incomplete','mixed_refuted'):
                obs=observations(n,'neutral','full')+observations(p,'possible','full' if k=='mixed_full' else 'partial_unique' if k=='mixed_incomplete' else 'full_counterexample')
                add(k,[cond(b,c)],k,claims,obs,k=='mixed_full',hidden_masks=[(n,12),(p,8 if k=='mixed_refuted' else 14)])
    obj={'schema':1,'experiment':'E-032','splits':list(SPLITS),'rows':rows,'bank':bank}
    (OUT/'cases.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    for split in SPLITS:
        v=[r for r in rows if r['split']==split];print(split,len(v),sum(bool(r['gold']) for r in v),len({r['text'] for r in v}))
    example=next(r for r in rows if r['id']=='test_0_n_full');v=bank[example['bank']]
    for fn,obj in [('evidence.json',v['packet']),('registry.json',v['registry']),('reference.json',example['reference'])]:
        (ROOT/'examples/formal_challenge'/fn).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
    for fn,pin in [('registry.sha256',v['pin']),('reference.sha256',example['reference_pin'])]:(ROOT/'examples/formal_challenge'/fn).write_text(pin+'\n')
if __name__=='__main__':main()
