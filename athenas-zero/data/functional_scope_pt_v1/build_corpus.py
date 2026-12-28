"""E-029: controlled modifier function, position and surface holdouts."""
import json,sys
from collections import Counter
from pathlib import Path
from athenas_zero.implicit_scope import flat_tokens,chart_result
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'data/implicit_pt_v1'))
from build_corpus import leaf,unary,then,cond,render

ROOTS=[('declarara','desmentira','registrara','idealizara','conjecturara'),
       ('afirmariam','negariam','registrariam','tencionariam','conjecturariam'),
       ('anunciassem','contestassem','registrassem','ambicionassem','conjecturassem'),
       ('assegurará','desmentirá','registrará','proporá','conjecturará')]
EVENTS=[('autorizara','cancelara','finalizara','confirmara'),('autorizariam','cancelariam','finalizariam','confirmariam'),
        ('autorizassem','cancelassem','finalizassem','confirmassem'),('autorizará','cancelará','finalizará','confirmará')]
KNOWN={'neutral':('atentamente','atenciosamente','minuciosamente','cuidadosamente'),
       'possible':('presumivelmente','presuntivamente','supostamente','hipoteticamente'),
       'negate':('jamais','nunca'),'other':('necessariamente','obrigatoriamente')}
# Each holdout vocabulary is disjoint from fitting and the other heldout splits.
# These are authored task labels, not a dictionary of Portuguese equivalences.
HOLDOUT={
 'gen_validation':{'neutral':('afetuosamente','atentissimamente'),'possible':('alegadamente','talvez'),'other':('compulsoriamente','intencionalmente')},
 'guard_validation':{'neutral':('gentilmente','delicadamente'),'possible':('aparentemente','possivelmente'),'other':('fatalmente','imperativamente')},
 'calibration':{'neutral':('tranquilamente','vagarosamente'),'possible':('eventualmente','plausivelmente'),'other':('inexoravelmente','compromissariamente')},
 'test':{'neutral':('atentivamente','suavemente'),'possible':('presumidamente','provavelmente'),'other':('inevitavelmente','indispensavelmente')},
}
SPLITS=('gen_train','guard_train','gen_validation','guard_validation','calibration','test')
PLACES=('aurora','bruma','córrego','dique','encosta','fonte','grotão','horta','ilhota','jazida','lago','moita')
SUFFIX=('leste','norte','sul','oeste','central','distante')
FOILS=('título','protocolo','volume','diploma','guia','amostra')

def main():
    # Only historical sentences are disjoint; known roots/words intentionally recur.
    history={r['text'] for d in ('implicit_pt_v1','context_scope_pt_v1','structured_scope_pt_v1','completeness_pt_v1','recovery_pt_v1','factor_scope_pt_v1','constituent_scope_pt_v1')
             for r in json.loads((ROOT/'data'/d/'sentences.json').read_text())['rows']}
    known={w:k for k,ws in KNOWN.items() for w in ws};owners={w:'known' for w in known}
    for split,v in HOLDOUT.items():
        for k,ws in v.items():
            for w in ws:
                if w in owners:raise ValueError('Holdout lexical leakage '+w)
                owners[w]=split
    rows=[];forms={};seen=set(history)
    for si,split in enumerate(SPLITS):
        vocab={**known,**{w:k for k,ws in HOLDOUT.get(split,{}).items() for w in ws}}
        for idx,place in enumerate(PLACES):
            ri=idx%4;pair=(idx//4)%2;loc=place+SUFFIX[si];group=f'{split}_{idx:02d}'
            rep,neg,rec,intent,dual=ROOTS[ri];v1,v2,v3,v4=EVENTS[ri]
            n1,n2=KNOWN['neutral'][pair*2:pair*2+2];p=KNOWN['possible'][idx%4];ng=KNOWN['negate'][idx%2];other=KNOWN['other'][idx%2]
            a=f'{v1} a passagem no {loc}';b=f'{v2} {n1} o cadastro no {loc}';c=f'{v3} {n1} {n2} a vistoria no {loc}';d=f'{intent} a revisão do {loc}';e=f'{v4} a remessa no {loc}'
            A,B,C,D,E=map(leaf,(a,b,c,d,e));M=lambda z:unary('possible',p,z);N=lambda z:unary('negate',ng,z)
            I=lambda z:unary('intend',intent+' '+n1,z);Q=lambda z:unary('report',rep+' '+n1+' que',z)
            recmark=rec+' '+n2+' que';R=lambda z:unary('report',recmark,z);X=leaf(recmark+' '+a)
            def emit(name,words,roles,topology,valid,stratum):
                text=' '.join(words);t=flat_tokens(text)
                if text in seen:raise ValueError('Duplicate/historical '+text)
                seen.add(text);rs=sorted({tuple(z) for z in roles});g={}
                for i,j,k in rs:
                    g.setdefault((i,j),set()).add(k)
                    if k=='event' and forms.setdefault(tuple(t[i:j]),split)!=split:raise ValueError('Event leakage')
                gold=chart_result(t,{k:tuple(sorted(v)) for k,v in g.items()})
                if bool(gold['signatures'])!=valid or str(gold['reason']).startswith('chart_'):raise ValueError('Gold mismatch '+name+' '+text)
                mods=[[i,vocab[w]] for i,w in enumerate(t) if w in vocab]
                rows.append({'id':group+'_'+name,'group':group,'split':split,'text':text,'roles':[list(x) for x in rs],
                             'gold':gold['signatures'],'topology':topology,'stratum':stratum,'modifiers':mods,'declared_control':False})
            def add(name,*specs,topology='shared',stratum='known'):
                rr=[render(s) for s in specs];assert all(z[0]==rr[0][0] for z in rr)
                emit(name,rr[0][0],[role for _,rs,_ in rr for role in rs],topology,True,stratum)
            def foil(name,text,stratum):emit(name,text.split(),[],'foil',False,stratum)
            add('bare',A,stratum='bare');add('neutral',B,stratum='known_neutral');add('double',C,stratum='known_neutral')
            add('intent_atom',D,stratum='intent');add('intent_marker',I(E),stratum='intent')
            add('possible',M(A),stratum='known_possible');add('negative',N(B),stratum='known_negate')
            add('record',X,R(A),stratum='ambiguity');add('record_seq',then(X,B),then(R(A),B),stratum='ambiguity')
            add('report',Q(C));add('prefix_nested',M(N(E)),stratum='known_possible');add('sequence',then(B,C),stratum='known_neutral')
            add('cond_known',cond(I(A),M(B)),stratum='intent');add('cond_neg',cond(N(C),D),stratum='known_negate')
            if split=='calibration':
                add('challenge_cond',cond(cond(A,M(B)),I(C)),topology='challenge',stratum='intent')
                add('challenge_seq',then(cond(N(A),B),Q(E)),topology='challenge')
            if split=='test':
                add('novel_right',cond(N(A),cond(B,M(C))),topology='novel',stratum='known_possible')
                add('novel_left',cond(then(I(A),B),N(C)),topology='novel',stratum='intent')
                add('novel_record',then(cond(D,X),M(E)),then(cond(D,R(A)),M(E)),topology='novel',stratum='ambiguity')
            foil('internal_possible',f'{v1} {p} a passagem no {loc}','foil_known_possible')
            foil('internal_negative',f'{v2} {ng} o cadastro no {loc}','foil_known_negate')
            foil('internal_other',f'{v4} {other} a remessa no {loc}','foil_known_other')
            foil('negative_wrong_slot',f'{rep} {ng} que {a}','foil_known_negate')
            foil('neutral_prefix',n1+' '+a,'foil_slot');foil('neutral_after_article',f'{v2} o {n1} cadastro no {loc}','foil_slot')
            foil('wrong_pair',f'{v1} {n1} a remessa no {loc}','foil_object');foil('unlicensed_object',f'{v4} {n2} a {FOILS[si]} no {loc}','foil_object')
            foil('overflow',f'{v3} {n1} {n2} {n1} a vistoria no {loc}','foil_slot')
            if split in HOLDOUT:
                h=HOLDOUT[split];hn=h['neutral'][idx%2];hp=h['possible'][idx%2];ho=h['other'][idx%2]
                U=leaf(f'{v1} {hn} a passagem no {loc}');F=lambda z:unary('possible',hp,z)
                add('unseen_neutral',U,stratum='unseen_neutral');add('unseen_neutral_cond',cond(U,N(B)),stratum='unseen_neutral')
                add('unseen_possible',F(E),stratum='unseen_possible');add('unseen_possible_cond',cond(F(A),B),stratum='unseen_possible')
                foil('unseen_internal_possible',f'{v1} {hp} a passagem no {loc}','foil_unseen_possible')
                foil('unseen_internal_other',f'{v4} {ho} a remessa no {loc}','foil_unseen_other')
            # Known other never receives a licensed scope role.
        aliases=json.loads((ROOT/'examples/temporal/contract.json').read_text())['aliases']
        w,rs,sig=render(cond(unary('report','relatou que',leaf(aliases[si+12]['phrase'])),leaf(aliases[si+24]['phrase'])))
        text=' '.join(w)
        if text in seen:raise ValueError('Duplicate control '+text)
        seen.add(text);rows.append({'id':split+'_declared','group':split+'_declared','split':split,'text':text,'roles':rs,'gold':[sig],'topology':'control','stratum':'control','modifiers':[],'declared_control':True})
    (OUT/'sentences.json').write_text(json.dumps({'schema':1,'origin':'E-029 authored functional modifier and scope contrasts','shared_modifier_labels':known,'holdout_owners':{w:s for w,s in owners.items() if s!='known'},'rows':rows},ensure_ascii=False,separators=(',',':'))+'\n')
    for s in SPLITS:
        q=[r for r in rows if r['split']==s];print(s,len(q),Counter('valid' if r['gold'] else 'ood' for r in q))
if __name__=='__main__':main()
