"""E-031 controlled counterfactuals; source registries are authored test fixtures."""
from __future__ import annotations
import json,sys
from pathlib import Path
from copy import deepcopy
from collections import Counter
from athenas_zero.portuguese import _digest
from athenas_zero.provenance import witness_sha
from athenas_zero.implicit_scope import flat_tokens,chart_result
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'data/implicit_pt_v1'))
from build_corpus import leaf,unary,cond,then,render
E030=json.loads((ROOT/'data/contextual_function_pt_v1/sentences.json').read_text())
CUES={'neutral':('modo','cuidado','ritmo','execução'),'possible':('hipótese','chance','dúvida','suspeita')}
ANCHORS={'neutral':('atentamente','atenciosamente'),'possible':('presumivelmente','presuntivamente')}
SPLITS={'calibration':('discretamente','tranquilamente','provavelmente','eventualmente','invariavelmente','peremptoriamente'),
        'test':('gentilmente','delicadamente','alegadamente','presumptivamente','inevitavelmente','taxativamente')}
# All words disjoint from E-030 fit/evaluation vocabulary, not necessarily earlier history.
VERBS=('autorizara','autorizariam','autorizassem','autorizará')
LOCATIONS=('pântano','rochedo','penhasco','mirante','planalto','arquipélago','enseada','recanto')
POS=('direct','derived')
NEG=('missing','duplicate','conflict','tampered','unknown_record','pin_mismatch','unverified','revoked','shared','multiparent')
FALSE=('false_unverified','false_shared','false_independent')

def support(word,kind,split):
    a,b,c,d=CUES[kind]
    if split=='calibration':
        frames=(f'o sumário citava {word} em referência a {a} e {b}',f'na glosa sobre {word} figuravam {c} com {d}')
        pair_frames=('o pesquisador traduziu {} o fragmento','a revisora comentou {} o manuscrito')
    else:
        frames=(f'o verbete registrava {word} junto das noções de {a} e {b}',f'na descrição de {word} apareciam {c} e {d}')
        pair_frames=('o cronista transcreveu {} a sentença','a analista resumiu {} o informe')
    return {'schema':1,'contexts':[{'word':word,'text':x} for x in frames],
            'pairs':[{'word':word,'source':f.format(word),'reference':f.format(anchor)} for f,anchor in zip(pair_frames,ANCHORS[kind])]}

def packet_for(plain,cond,prefix):
    reg={'schema':1,'sources':[],'records':[]};packet={'schema':1,'contexts':[],'pairs':[]}
    def source(id,parents=(),trust='authorized'):
        reg['sources'].append({'id':id,'parents':list(parents),'trust':'derived' if parents else trust});return id
    def root(i,trust='authorized'):return source(prefix+'_r'+str(i),trust=trust)
    if cond in ('shared','false_shared','multiparent'):common=root('common')
    for i,(ch,w) in enumerate((ch,w) for ch in ('contexts','pairs') for w in plain[ch]):
        trust=('unverified' if cond in ('unverified','false_unverified') and i==0 else 'revoked' if cond=='revoked' and i==0 else 'authorized')
        r=root(i,trust)
        if cond in ('shared','false_shared') and i in (0,2):r=source(prefix+'_d'+str(i),[common])
        elif cond=='multiparent' and i in (0,3):r=source(prefix+'_d'+str(i),[r,common])
        elif cond=='derived':r=source(prefix+'_d'+str(i),[r])
        rid=prefix+'_e'+str(i)
        reg['records'].append({'id':rid,'source':r,'sha256':witness_sha(ch,w)})
        packet[ch].append({'record':rid,'witness':deepcopy(w)})
    pin=_digest(reg)
    if cond=='duplicate':packet['contexts'][1]=deepcopy(packet['contexts'][0])
    if cond=='missing':packet['pairs'].pop()
    if cond=='tampered':packet['contexts'][0]['witness']['text']+=' também'
    if cond=='unknown_record':packet['pairs'][0]['record']=prefix+'_unknown'
    if cond=='pin_mismatch':pin='0'*64
    return packet,reg,pin

def main():
    oldwords=set(E030['known'])|set(E030['holdout_owners']);assert not oldwords&{w for ws in SPLITS.values() for w in ws}
    history={flat_tokens(r['text']) for p in (ROOT/'data').glob('*/sentences.json') if p.parent!=OUT for r in json.loads(p.read_text()).get('rows',[]) if isinstance(r.get('text'),str) and len(r['text'])<=512 and p.parent.name in ('implicit_pt_v1','context_scope_pt_v1','structured_scope_pt_v1','completeness_pt_v1','recovery_pt_v1','factor_scope_pt_v1','constituent_scope_pt_v1','functional_scope_pt_v1','contextual_function_pt_v1')}
    rows=[];bank={};seen={};used=set()
    for split,words in SPLITS.items():
        for i,loc in enumerate(LOCATIONS):
            g=f'{split}_{i}';v=VERBS[i%4];place=loc+('violeta' if split=='calibration' else 'prateado')
            n,p,o=words[i%2],words[2+i%2],words[4+i%2]
            a=leaf(f'{v} a passagem no {place}');b=leaf(f'{v} {n} a passagem no {place}');c=unary('possible',p,a)
            rep=('registrara','registrariam','registrassem','registrará')[i%4]+' atentamente que'
            d=leaf(rep+' '+f'{v} a passagem no {place}');e=unary('report',rep,a)
            def add(label,specs,kind,word=None,cls=None,valid=True,foiltext=None):
                if specs:
                    rendered=[render(x) for x in specs];assert all(x[0]==rendered[0][0] for x in rendered)
                    tokens=tuple(rendered[0][0]);roles={}
                    for _,rr,_ in rendered:
                        for x,y,k in rr:roles.setdefault((x,y),set()).add(k)
                    gold=chart_result(tokens,{k:tuple(sorted(v)) for k,v in roles.items()})['signatures'];assert gold
                else:tokens=flat_tokens(foiltext);gold=[]
                tokens=flat_tokens(' '.join(tokens))
                if tokens in history or seen.setdefault(tokens,split)!=split:raise ValueError('Target leakage')
                case=g+'_'+label;assert case not in used;used.add(case)
                text=' '.join(tokens);plain=support(word,cls,split) if word else {'schema':1,'contexts':[],'pairs':[]}
                if kind=='conflict':plain['pairs']=support(word,'possible' if cls=='neutral' else 'neutral',split)['pairs']
                packet,reg,pin=packet_for(plain,kind,case);bank[case]={'packet':packet,'registry':reg,'pin':pin}
                rows.append({'id':case,'group':g,'split':split,'text':text,'condition':kind,'gold':gold if valid else [],'structural_gold':gold,'word':word,'class':cls,'require_refusal':not valid})
            add('known',[a],'known')
            add('ambiguous',[d,e],'known_ambiguous')
            for k,word,cls,spec in [('n',n,'neutral',b),('p',p,'possible',c)]:
                for condname in POS+NEG:add(k+'_'+condname,[spec],condname,word,cls,condname in POS)
            add('composed',[cond(b,a)],'composed',n,'neutral')
            add('foil',[],'structural_foil',valid=False,foiltext=f'{v} atentamente a remessa no {place}')
            for kind in FALSE:add(kind,[],kind,o,'neutral',False,foiltext=f'{v} {o} a passagem no {place}')
    obj={'schema':1,'experiment':'E-031','splits':list(SPLITS),'rows':rows,'bank':bank}
    (OUT/'cases.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    for split in SPLITS:
        q=[r for r in rows if r['split']==split];print(split,len(q),Counter(bool(r['gold']) for r in q),len({r['text'] for r in q}))
    example=bank['test_0_n_derived']
    for k,file in [('packet','evidence.json'),('registry','registry.json')]:
        (ROOT/'examples/provenance'/file).write_text(json.dumps(example[k],ensure_ascii=False,indent=2)+'\n')
    (ROOT/'examples/provenance/registry.sha256').write_text(example['pin']+'\n')
if __name__=='__main__':main()
