"""E-030: new lexical surfaces with separate contextual and aligned evidence.
No labels are included in the runtime evidence objects. The authored labels are
for training/evaluation. Gold is conditional on the controlled task contract.
"""
import json,sys
from pathlib import Path
from collections import Counter
from athenas_zero.implicit_scope import flat_tokens,chart_result
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'data/implicit_pt_v1'))
from build_corpus import leaf,unary,then,cond,render
ROOTS=[('declarara','desmentira','registrara','idealizara','conjecturara'),('afirmariam','negariam','registrariam','tencionariam','conjecturariam'),('anunciassem','contestassem','registrassem','ambicionassem','conjecturassem'),('assegurará','desmentirá','registrará','proporá','conjecturará')]
EVENTS=[('autorizara','cancelara','finalizara','confirmara'),('autorizariam','cancelariam','finalizariam','confirmariam'),('autorizassem','cancelassem','finalizassem','confirmassem'),('autorizará','cancelará','finalizará','confirmará')]
KNOWN={'neutral':('atentamente','atenciosamente','minuciosamente','cuidadosamente'),'possible':('presumivelmente','presuntivamente','supostamente','hipoteticamente'),'negate':('jamais','nunca'),'other':('necessariamente','obrigatoriamente')}
SPLITS=('gen_train','guard_train','gen_validation','guard_validation','calibration','test')
HOLDOUT={
 'gen_validation':{'neutral':('cordialmente','meticulosamente'),'possible':('putativamente','conjeturalmente'),'other':('forçosamente','mandatoriamente')},
 'guard_validation':{'neutral':('moderadamente','silenciosamente'),'possible':('teoricamente','verossimilmente'),'other':('imperiosamente','coercivamente')},
 'calibration':{'neutral':('zelosamente','serenamente'),'possible':('plausivelmente','aparentemente'),'other':('inelutavelmente','impreterivelmente')},
 'test':{'neutral':('primorosamente','pacientemente'),'possible':('presumidamente','possivelmente'),'other':('inexoravelmente','compulsoriamente')},
}
# Shared cue vocabulary, but context combinations and frames differ. Descriptions
# are deliberately controlled evidence, not unconstrained natural conversations.
CUES={'neutral':('maneira','ritmo','cuidado','modo','detalhe','execução'),
      'possible':('dúvida','incerteza','chance','hipótese','possibilidade','suspeita'),
      'negate':('ausência','negação','inexistência','recusa','exclusão','impossibilidade'),
      'other':('obrigação','dever','exigência','necessidade','imposição','ordem')}
TRAIN_FRAMES=('a expressão {w} descrevia {a} e {b}','o exemplo com {w} salientava {a} além de {b}',
              'na explicação de {w} constavam {a} e {b}','a nota para {w} mencionava {a} juntamente com {b}')
EVAL_FRAMES={
 'gen_validation':('a testemunha empregou {w} no trecho relativo a {a} com {b}','o comentário sobre {w} destacava {a} e {b}'),
 'guard_validation':('o leitor interpretou {w} em relação a {a} e {b}','o redator associava {w} a {a} juntamente com {b}'),
 'calibration':('a passagem contendo {w} tratava de {a} combinada com {b}','a análise da expressão {w} citava {a} e {b}'),
 'test':('o relato que continha {w} indicava {a} além de {b}','a observação acerca de {w} relacionava {a} com {b}'),
}
PLACES=('areal','bosque','cais','duna','estreito','farol','grotão','horizonte')
SUFFIX=('branco','verde','amarelo','azul','cinza','dourado')
FOILS=('recibo','pauta','carimbo','livrete','cartaz','bilhete')


def support(word,k,split,kind='agree'):
    a=[];b=[]
    ck=k;pk=k
    if kind=='conflict':pk='possible' if k=='neutral' else 'neutral'
    if kind=='corrupt':ck=pk='neutral'
    if kind not in ('missing','pair_only'):
        fs=EVAL_FRAMES[split];cs=CUES[ck]
        a=[fs[0].format(w=word,a=cs[0],b=cs[3]),fs[1].format(w=word,a=cs[1],b=cs[4])]
        if kind=='duplicates':a=[a[0],a[0]]
        if kind=='context_conflict':a[1]=fs[1].format(w=word,a=CUES['possible' if k!='possible' else 'neutral'][1],b=CUES['possible' if k!='possible' else 'neutral'][4])
    if kind not in ('missing','context_only'):
        # Distinct pair skeletons and anchors; task-local paraphrase claims.
        anchors=KNOWN[pk][:2]
        skeletons={
          'gen_validation':('a pessoa falou {w} sobre o arquivo','o relato foi redigido {w} naquela manhã'),
          'guard_validation':('o técnico examinou {w} a ficha','a mensagem foi escrita {w} naquele dia'),
          'calibration':('a assistente descreveu {w} o aviso','o depoimento foi anotado {w} na sala'),
          'test':('o supervisor relatou {w} o ocorrido','o documento foi preparado {w} na reunião'),
        }[split]
        b=[{'source':f.format(w=word),'reference':f.format(w=x)} for f,x in zip(skeletons,anchors)]
        if kind=='duplicates':b=[b[0],b[0]]
    return {'schema':1,'contexts':[{'word':word,'text':x} for x in a],
            'pairs':[{'word':word,**x} for x in b]}


def main():
    history={r['text'] for d in ('implicit_pt_v1','context_scope_pt_v1','structured_scope_pt_v1','completeness_pt_v1','recovery_pt_v1','factor_scope_pt_v1','constituent_scope_pt_v1','functional_scope_pt_v1')
             for r in json.loads((ROOT/'data'/d/'sentences.json').read_text())['rows']}
    known={w:k for k,ws in KNOWN.items() for w in ws};owners={w:'known' for w in known}
    for s,hs in HOLDOUT.items():
        for k,ws in hs.items():
            for w in ws:
                if w in owners:raise ValueError('Held-out lexical overlap')
                owners[w]=s
    training=[];seenctx=set()
    for k,words in KNOWN.items():
        cues=CUES[k]
        for j,f in enumerate(TRAIN_FRAMES):
            for i in range(len(cues)):
                w=words[(i+j)%len(words)];v=f.format(w=w,a=cues[i],b=cues[(i+1+j%2)%len(cues)])
                mask=v.replace(w,'@word')
                if mask in seenctx:raise ValueError('Duplicate masked train context')
                seenctx.add(mask);training.append({'word':w,'text':v,'label':k,'family':f'train_{k}_{j}_{i}'})
    rows=[];support_bank={'none':{'schema':1,'contexts':[],'pairs':[]}};seen=set(history);forms={}
    for si,split in enumerate(SPLITS):
        vocab={**known,**{w:k for k,ws in HOLDOUT.get(split,{}).items() for w in ws}}
        for idx,place in enumerate(PLACES):
            ri=idx%4;pair=(idx//4)%2;loc=place+SUFFIX[si]+'novo';group=f'{split}_{idx:02d}'
            rep,neg,rec,intent,dual=ROOTS[ri];v1,v2,v3,v4=EVENTS[ri];n1,n2=KNOWN['neutral'][pair*2:pair*2+2];p=KNOWN['possible'][idx%4];ng=KNOWN['negate'][idx%2]
            aa=f'{v1} a passagem no {loc}';bb=f'{v2} {n1} o cadastro no {loc}';cc=f'{v3} {n1} {n2} a vistoria no {loc}';dd=f'{intent} a revisão do {loc}';ee=f'{v4} a remessa no {loc}'
            A,B,C,D,E=map(leaf,(aa,bb,cc,dd,ee));M=lambda x:unary('possible',p,x);N=lambda x:unary('negate',ng,x);I=lambda x:unary('intend',intent+' '+n1,x);Q=lambda x:unary('report',rep+' '+n1+' que',x)
            recmark=rec+' '+n2+' que';R=lambda x:unary('report',recmark,x);X=leaf(recmark+' '+aa)
            def evidence(word,k,kind):
                id=f'{split}_{word}_{kind}';support_bank.setdefault(id,support(word,k,split,kind));return id
            def emit(name,words,roles,stratum,topology='shared',support_id='none',refusal=False):
                text=' '.join(words);t=flat_tokens(text)
                if text in seen:raise ValueError('Duplicate/historical '+text)
                seen.add(text);rs=sorted(set(tuple(z) for z in roles));g={}
                for i,j,k in rs:
                    g.setdefault((i,j),set()).add(k)
                    if k=='event' and forms.setdefault(t[i:j],split)!=split:raise ValueError('Event surface overlap')
                gold=chart_result(t,{ij:tuple(sorted(v)) for ij,v in g.items()})
                if str(gold['reason']).startswith('chart_'):raise ValueError('Gold limit')
                structural=gold['signatures'];expected=[] if refusal else structural
                rows.append({'id':group+'_'+name,'group':group,'split':split,'text':text,'roles':[list(z) for z in rs],'gold':expected,'structural_gold':structural,'stratum':stratum,'topology':topology,
                             'modifiers':[[i,vocab[w]] for i,w in enumerate(t) if w in vocab], 'evidence_id':support_id,'require_refusal':refusal,'declared_control':False})
            def add(name,*specs,stratum='known',topology='shared',support_id='none',refusal=False):
                rr=[render(z) for z in specs];assert all(x[0]==rr[0][0] for x in rr)
                before=len(rows);emit(name,rr[0][0],[x for _,rs,_ in rr for x in rs],stratum,topology,support_id,refusal);assert len(rows)==before+1 and rows[-1]['structural_gold']
            def foil(name,text,stratum,sid='none'):
                emit(name,text.split(),[],stratum,'foil',sid);assert not rows[-1]['gold']
            add('bare',A);add('neutral',B,stratum='known_neutral');add('double',C,stratum='known_neutral');add('intent_atom',D,stratum='intent');add('intent',I(E),stratum='intent')
            add('possible',M(A),stratum='known_possible');add('negative',N(B),stratum='known_negate');add('record',X,R(A),stratum='ambiguity');add('record_seq',then(X,B),then(R(A),B),stratum='ambiguity');add('report',Q(C));add('nested',M(N(E)));add('sequence',then(B,C));add('cond',cond(I(A),M(B)));add('condneg',cond(N(C),D))
            if split=='calibration':add('challenge',cond(cond(A,M(B)),I(C)),topology='challenge');add('challenge2',then(cond(N(A),B),Q(E)),topology='challenge')
            if split=='test':add('novel1',cond(N(A),cond(B,M(C))),topology='novel');add('novel2',cond(then(I(A),B),N(C)),topology='novel');add('novel3',then(cond(D,X),M(E)),then(cond(D,R(A)),M(E)),topology='novel')
            foil('internal_possible',f'{v1} {p} a passagem no {loc}','foil_internal');foil('internal_negate',f'{v2} {ng} o cadastro no {loc}','foil_internal');foil('other',f'{v4} {KNOWN["other"][idx%2]} a remessa no {loc}','foil_other');foil('wrongobj',f'{v1} {n1} a remessa no {loc}','foil_object');foil('unknownobj',f'{v4} {n1} a {FOILS[si]} no {loc}','foil_object');foil('slot',f'{v2} o {n1} cadastro no {loc}','foil_slot')
            if split in HOLDOUT:
                h=HOLDOUT[split];hn=h['neutral'][idx%2];hp=h['possible'][idx%2];ho=h['other'][idx%2];U=leaf(f'{v1} {hn} a passagem no {loc}');F=lambda z:unary('possible',hp,z)
                ns=evidence(hn,'neutral','agree');ps=evidence(hp,'possible','agree');os=evidence(ho,'other','agree')
                add('newneutral',U,stratum='unseen_neutral',support_id=ns);add('newneutral2',cond(U,N(B)),stratum='unseen_neutral',support_id=ns)
                add('newpossible',F(E),stratum='unseen_possible',support_id=ps);add('newpossible2',cond(F(A),B),stratum='unseen_possible',support_id=ps)
                if split=='calibration':
                    add('newneutral_challenge',cond(cond(U,A),M(B)),stratum='unseen_neutral',topology='challenge',support_id=ns)
                    add('newpossible_challenge',then(cond(F(A),B),Q(E)),stratum='unseen_possible',topology='challenge',support_id=ps)
                if split=='test':
                    add('newneutral_novel',cond(N(A),cond(U,I(E))),stratum='unseen_neutral',topology='novel',support_id=ns)
                    add('newpossible_novel',cond(then(F(A),B),I(D)),stratum='unseen_possible',topology='novel',support_id=ps)
                foil('newinternal',f'{v1} {hp} a passagem no {loc}','foil_new_internal',ps);foil('newother',f'{v4} {ho} a remessa no {loc}','foil_new_other',os)
                # Structurally possible under oracle; operationally require refusal with absent/conflicting evidence.
                add('missing',then(U,C),stratum='foil_missing',support_id=evidence(hn,'neutral','missing'),refusal=True)
                add('context_only',then(C,U),stratum='foil_context_only',support_id=evidence(hn,'neutral','context_only'),refusal=True)
                add('pair_only',F(B),stratum='foil_pair_only',support_id=evidence(hp,'possible','pair_only'),refusal=True)
                add('conflict',cond(U,E),stratum='foil_conflict',support_id=evidence(hn,'neutral','conflict'),refusal=True)
                add('duplicate',F(C),stratum='foil_duplicate',support_id=evidence(hp,'possible','duplicates'),refusal=True)
                add('context_conflict',F(D),stratum='foil_context_conflict',support_id=evidence(hp,'possible','context_conflict'),refusal=True)
                # A separate counterexample stratum: both supplied channels lie about a non-neutral expression.
                foil('joint_corrupt',f'{v1} {ho} a passagem no {loc}','foil_joint_corrupt',evidence(ho,'other','corrupt'))
        aliases=json.loads((ROOT/'examples/temporal/contract.json').read_text())['aliases'];w,rs,sig=render(cond(unary('report','relatou que',leaf(aliases[si+18]['phrase'])),leaf(aliases[si+35]['phrase'])))
        text=' '.join(w)
        if text in seen:raise ValueError('Duplicate declared')
        seen.add(text);rows.append({'id':split+'_declared','group':split+'_declared','split':split,'text':text,'roles':rs,'gold':[sig],'structural_gold':[sig],'stratum':'control','topology':'control','modifiers':[],'evidence_id':'none','require_refusal':False,'declared_control':True})
    (OUT/'sentences.json').write_text(json.dumps({'schema':1,'origin':'E-030 controlled evidence-conditioned lexical transfer','known':known,'holdout_owners':{w:s for w,s in owners.items() if s!='known'},'context_train':training,'support':support_bank,'rows':rows},ensure_ascii=False,separators=(',',':'))+'\n')
    for s in SPLITS:
        q=[r for r in rows if r['split']==s];print(s,len(q),Counter('valid' if r['gold'] else 'refuse' for r in q))
if __name__=='__main__':main()
