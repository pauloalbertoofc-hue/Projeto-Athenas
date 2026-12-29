"""E-033 bit-mask declarations and gate netlists generated without the executor."""
from __future__ import annotations
import importlib.util,json,sys
from copy import deepcopy
from pathlib import Path
from athenas_zero.portuguese import _digest
from athenas_zero.implicit_scope import flat_tokens,chart_result
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'data/implicit_pt_v1'))
from build_corpus import leaf,unary,cond,render
spec=importlib.util.spec_from_file_location('challenge_fixture',ROOT/'data/formal_challenge_pt_v1/build_corpus.py')
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
MASKS=prev.MASKS
SPLITS={'calibration':('precisamente','deliberadamente','incertamente','duvidosamente'),
        'test':('habilmente','suavemente','imaginavelmente','factivelmente')}
VERBS=('autorizara','autorizariam','autorizassem','autorizará')
LOCATIONS=('riacho','lagoa','promontório','vale','jardim','vereda','costão','terraço')
CONDITIONS=('full','missing_declared','partial','repeated','false_table','false_program','partial_false','inconsistent','refuted','outside_family','partial_hidden','missing_program','program_pin','program_target','reference_pin','reference_target','shared_origin','missing_witnesses','coherent_false')
POS={'full','missing_declared','partial','repeated'}
def support(word,kind,split):
    a,b,c,d=prev.prev.CUES[kind]
    if split=='calibration':
        frames=(f'o catálogo explicava {word} mediante {a} e {b}',f'o resumo sobre {word} reuniu {c} associado a {d}')
        pairs=('o auditor descreveu {} a lista','a autora revisou {} o capítulo')
    else:
        frames=(f'o articulista associou {word} a {a} e {b}',f'o caderno acerca de {word} mencionava {c} com {d}')
        pairs=('a editora registrou {} a nota','o revisor examinou {} o texto')
    return {'schema':1,'contexts':[{'word':word,'text':x} for x in frames],
            'pairs':[{'word':word,'source':f.format(word),'reference':f.format(anchor)} for f,anchor in zip(pairs,prev.prev.ANCHORS[kind])]}
def circuit(word,mask,variant):
    gates=[]
    def gate(op,*args):
        id='g'+str(len(gates));gates.append({'id':id,'op':op,'args':list(args)});return id
    if variant==0 and mask in (12,14,8,3):
        output={12:lambda:'a',14:lambda:gate('or','a','b'),8:lambda:gate('and','a','b'),3:lambda:gate('not','a')}[mask]()
    elif variant==1 and mask in (12,14,8,3):
        output={12:lambda:gate('not',gate('not','a')),14:lambda:gate('nand',gate('not','a'),gate('not','b')),8:lambda:gate('not',gate('nand','a','b')),3:lambda:gate('nand','a','a')}[mask]()
    else:
        # Canonical disjunctive normal form, no call to circuit runtime.
        terms=[]
        for i in range(4):
            if (mask>>i)&1:
                x='a' if i//2 else gate('not','a');y='b' if i%2 else gate('not','b')
                terms.append(gate('and',x,y))
        output=terms[0] if terms else gate('const0')
        for t in terms[1:]:output=gate('or',output,t)
    return {'word':word,'gates':gates,'output':output}
def obs(word,mask,indices):return prev.observe(word,mask,indices)
def setting(word,cls,kind,variant):
    m=MASKS[cls];actual=m;program=m;declared=m;ix=list(range(4))
    if kind=='missing_declared':ix=[]
    elif kind=='partial':ix=[1,2]
    elif kind=='repeated':ix=[0,0,0,0]
    elif kind=='false_table':actual=program=MASKS['other']
    elif kind=='false_program':program=MASKS['other']
    elif kind=='partial_false':declared=m^1;ix=[0]
    elif kind=='refuted':actual=program=declared=MASKS['other']
    elif kind=='outside_family':actual=program=declared=6
    elif kind=='partial_hidden':actual=program=m^8;ix=[1,2]
    elif kind=='coherent_false':actual=MASKS['other']
    observations=obs(word,declared,ix)
    if kind=='inconsistent':observations+=obs(word,m^1,[0])
    circuits=[] if kind=='missing_program' else [circuit(word,program,variant)]
    return observations,circuits,actual
def main():
    oldwords=set(prev.prev.E030['known'])|set(prev.prev.E030['holdout_owners'])|{w for ws in prev.prev.SPLITS.values() for w in ws}|{w for ws in prev.SPLITS.values() for w in ws}
    assert not oldwords&{w for ws in SPLITS.values() for w in ws}
    old=set()
    for name in ('implicit_pt_v1','context_scope_pt_v1','structured_scope_pt_v1','completeness_pt_v1','recovery_pt_v1','factor_scope_pt_v1','constituent_scope_pt_v1','functional_scope_pt_v1','contextual_function_pt_v1'):
        old.update(flat_tokens(r['text']) for r in json.loads((ROOT/'data'/name/'sentences.json').read_text())['rows'])
    for name in ('provenance_pt_v1','formal_challenge_pt_v1'):
        old.update(flat_tokens(r['text']) for r in json.loads((ROOT/'data'/name/'cases.json').read_text())['rows'])
    rows=[];bank={};seen={};ids=set()
    for split,words in SPLITS.items():
        for i,loc in enumerate(LOCATIONS):
            group=f'{split}_{i}';v=VERBS[i%4];place=loc+('âmbar' if split=='calibration' else 'rubi');variant=(i+(split=='test'))%3
            n,p=words[i%2],words[2+i%2];a=leaf(f'{v} a passagem no {place}');b=leaf(f'{v} {n} a passagem no {place}');c=unary('possible',p,a)
            rep=('registrara','registrariam','registrassem','registrará')[i%4]+' atentamente que'
            d=leaf(rep+' '+f'{v} a passagem no {place}');e=unary('report',rep,a)
            def add(label,specs,kind,claims=(),observations=(),circuits=(),valid=True,foiltext=None,provenance_condition='direct',hidden_masks=()):
                if specs:
                    rr=[render(z) for z in specs];assert all(x[0]==rr[0][0] for x in rr);t=flat_tokens(' '.join(rr[0][0]));rs={}
                    for _,roles,_ in rr:
                        for x,y,k in roles:rs.setdefault((x,y),set()).add(k)
                    structural=chart_result(t,{k:tuple(sorted(v)) for k,v in rs.items()})['signatures'];assert structural
                else:t=flat_tokens(foiltext);structural=[]
                if t in old or seen.setdefault(t,split)!=split:raise ValueError('Target leakage')
                case=group+'_'+label;assert case not in ids;ids.add(case)
                plain={'schema':1,'contexts':[],'pairs':[]}
                for w,k in claims:
                    ev=support(w,k,split)
                    for ch in ('contexts','pairs'):plain[ch]+=ev[ch]
                bank_id=group+'_'+('_'.join(w for w,k in claims) or 'empty')+'_'+provenance_condition
                if bank_id not in bank:
                    packet,reg,pin=prev.prev.packet_for(plain,provenance_condition,bank_id)
                    bank[bank_id]={'packet':packet,'registry':reg,'pin':pin}
                ref={'schema':1,'kind':'boolean_modifier_probe','target_sha256':_digest(list(t)),'observations':list(observations)}
                program={'schema':1,'kind':'boolean_circuit_reference','target_sha256':_digest(list(t)),'circuits':list(circuits)}
                if kind=='program_target':program['target_sha256']=_digest(['outro','alvo'])
                if kind=='reference_target':ref['target_sha256']=_digest(['outro','alvo'])
                ref_pin=_digest(ref);prog_pin=_digest(program)
                if kind=='program_pin':
                    program=deepcopy(program);program['circuits'][0]['output']='b'
                if kind=='reference_pin':
                    ref=deepcopy(ref);ref['observations'][0]['observed']^=1
                rows.append({'id':case,'group':group,'split':split,'text':' '.join(t),'condition':kind,'gold':structural if valid else [],'structural_gold':structural,'claims':list(claims),'latent_masks':list(hidden_masks),'bank':bank_id,'reference':ref,'reference_pin':ref_pin,'program':program,'program_pin':prog_pin})
            add('known',[a],'known');add('ambiguous',[d,e],'known_ambiguous')
            add('foil',[],'structural_foil',valid=False,foiltext=f'{v} atentamente a remessa no {place}')
            for label,w,k,tree in [('n',n,'neutral',b),('p',p,'possible',c)]:
                for kind in CONDITIONS:
                    o,pr,actual=setting(w,k,kind,variant)
                    add(label+'_'+kind,[tree],kind,[(w,k)],o,pr,kind in POS,provenance_condition='shared' if kind=='shared_origin' else 'missing' if kind=='missing_witnesses' else 'direct',hidden_masks=[(w,actual)])
            claims=[(n,'neutral'),(p,'possible')]
            for kind,h in [('mixed_full','full'),('mixed_partial','missing_declared'),('mixed_divergence','partial_false'),('mixed_missing_circuit','missing_program')]:
                o1,c1,m1=setting(n,'neutral','full',variant);o2,c2,m2=setting(p,'possible',h,(variant+1)%3)
                add(kind,[cond(b,c)],kind,claims,o1+o2,c1+c2,kind in ('mixed_full','mixed_partial'),hidden_masks=[(n,m1),(p,m2)])
    obj={'schema':1,'experiment':'E-033','splits':list(SPLITS),'rows':rows,'bank':bank}
    (OUT/'cases.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    for split in SPLITS:
        v=[r for r in rows if r['split']==split];print(split,len(v),sum(bool(r['gold']) for r in v),len({r['text'] for r in v}))
    example=next(r for r in rows if r['id']=='test_0_n_missing_declared');v=bank[example['bank']]
    for fn,o in [('evidence.json',v['packet']),('registry.json',v['registry']),('reference.json',example['reference']),('program.json',example['program'])]:
        (ROOT/'examples/replay'/fn).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    for fn,pin in [('registry.sha256',v['pin']),('reference.sha256',example['reference_pin']),('program.sha256',example['program_pin'])]:(ROOT/'examples/replay'/fn).write_text(pin+'\n')
if __name__=='__main__':main()
