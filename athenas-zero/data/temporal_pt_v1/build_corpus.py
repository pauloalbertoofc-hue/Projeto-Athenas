import json,unicodedata
from pathlib import Path
# Independent scenario authoring. No import of temporal.py, no loading contract,
# no generated expectations from parser. Explicit gold states below are manually
# specified, then other predicate defaults to unknown.
root=Path(__file__).resolve().parents[2]
pairs_by_arity={1:('ready','trained'),2:('access','reserve')}
old=set()
def norm(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
for i in (1,2,3):
 for x in json.loads((root/f'data/semantic_pt_v{i}/corpus.json').read_text())['rows']:
  old.add((norm(x['phrase']),x['arity']))
rows=[];seen=set();group_labels={}
def append(split,group,arity,phrase,terminal,order,*,initial=None,semantic=None,family='sequence'):
    key=(norm(phrase),arity,tuple(sorted((initial or {}).items())))
    if key in seen:raise RuntimeError(('duplicate',key))
    if (key[0],arity) in old:raise RuntimeError(('historical duplicate',phrase))
    seen.add(key)
    if terminal is not None:
        terminal={p:terminal.get(p,(initial or {}).get(p,'unknown')) for p in pairs_by_arity[arity]}
        if semantic is None:semantic=sorted(p for p,v in terminal.items() if v=='active')
    else:assert order is None
    if semantic is None:semantic=[]
    group_id=split+'_'+group
    group_labels.setdefault(group_id,0);group_labels[group_id]+=1
    rows.append({'id':f'{group_id}_{group_labels[group_id]:02d}','split':split,'group':group_id,'family':family,
        'arity':arity,'text':phrase,'initial':initial or {},'expected_terminal':terminal,'expected_order':order,
        'semantic_labels':sorted(semantic)})
def couple(split,group,a,p,on,off,join1=' depois ',join2=None,family='reversal',initial=None):
    append(split,group,a,on+join1+off,{p:'inactive'},[0,1],initial=initial,family=family)
    append(split,group,a,off+(join2 or join1)+on,{p:'active'},[0,1],initial=initial,family=family)
def retrospect(split,group,a,p,on,off,off_inf):
    append(split,group,a,on+' antes de '+off_inf,{p:'inactive'},[0,1],family='retrospection')
    append(split,group,a,on+' depois de '+off_inf,{p:'active'},[1,0],family='retrospection')
def triple(split,group,a,p,on,off,restore,con):
    append(split,group,a,on+con+off+con+restore,{p:'active'},[0,1,2],family='three_events')
    append(split,group,a,on+con+restore+con+off,{p:'inactive'},[0,1,2],family='three_events')
def cases(split,p,a,on,off,restore,offinf,lost,other,otheron,otheroff):
    # Same morphological families but fresh combinations in each split.
    tag=p+'_'
    j=' em seguida ' if split=='development' else ' e depois '
    couple(split,tag+'reverse',a,p,on,off,j)
    retrospect(split,tag+'retro',a,p,on,off,offinf)
    triple(split,tag+'triple',a,p,on,off,restore,' então ' if split=='development' else ' e então ')
    # Negation acts on occurrence, not terminal value.
    append(split,tag+'neg',a,on+j+'não '+off,{p:'active'},[0,1],family='negation')
    append(split,tag+'neg',a,'não '+on+j+off,{p:'inactive'},[0,1],family='negation')
    # Losing evidence resets knowledge to unknown, not inactive.
    append(split,tag+'unknown',a,on+j+lost,{p:'unknown'},[0,1],family='unknown_terminal')
    append(split,tag+'unknown',a,lost+j+on,{p:'active'},[0,1],family='unknown_terminal')
    # Initial hypothesis effects; two different initial scenarios, distinct inputs.
    append(split,tag+'initial',a,'não '+off,{p:'active'},[0],initial={p:'active'},family='initial_state')
    append(split,tag+'initial',a,'não '+off,{p:'inactive'},[0],initial={p:'inactive'},family='initial_state')
    # Multiple independent relation coordinates.
    append(split,tag+'multi',a,on+j+otheron,{p:'active',other:'active'},[0,1],family='multi_relation')
    append(split,tag+'multi',a,on+j+otheroff,{p:'active',other:'inactive'},[0,1],family='multi_relation')
    # Valid prefix, invalid suffix; no partial output. Scope ambiguity.
    append(split,tag+'unsupported',a,on+j+'talvez '+off,None,None,family='unsupported_scope')
    append(split,tag+'unsupported',a,on+' depois de '+offinf+j+restore,None,None,family='unsupported_scope')
# Different lexical aliases and connectors for the two scenario sets.
dev=[
 ('access',2,'liberou o acesso','bloqueou o acesso','restabeleceu o acesso','bloquear o acesso','perdeu a informação de acesso','reserve','confirmou a reserva','cancelou a reserva'),
 ('reserve',2,'confirmou a reserva','cancelou a reserva','reativou a reserva','cancelar a reserva','perdeu o registro da reserva','access','liberou o acesso','bloqueou o acesso'),
 ('ready',1,'concluiu o preparo','perdeu a prontidão','ficou pronta','perder a prontidão','perdeu o registro de prontidão','trained','concluiu o treinamento','perdeu a certificação'),
 ('trained',1,'concluiu o treinamento','perdeu a certificação','obteve a capacitação','perder a certificação','perdeu o registro da formação','ready','concluiu o preparo','perdeu a prontidão')]
test=[
 ('access',2,'concedeu entrada','cassou a autorização','restabeleceu o acesso','cassar a autorização','perdeu a informação de acesso','reserve','registrou a reserva','desfez a reserva'),
 ('reserve',2,'registrou a reserva','revogou a reserva','reativou a reserva','revogar a reserva','perdeu o registro da reserva','access','restabeleceu o acesso','revogou a entrada'),
 ('ready',1,'finalizou os preparativos','interrompeu o preparo','ficou pronta','interromper o preparo','perdeu o registro de prontidão','trained','renovou a certificação','invalidou a formação'),
 ('trained',1,'renovou a certificação','teve a capacitação revogada','obteve a capacitação','ter a capacitação revogada','perdeu o registro da formação','ready','ficou pronta','desfez os preparativos')]
for x in dev:cases('development',*x)
for x in test:cases('test',*x)
# Further test groups, same-bag pairs with new connector and aliases, and
# alternatives not covered by the frozen vocabulary.
for p,a,on,off,restore,offinf,lost,other,otheron,otheroff in test:
    couple('test',p+'_reverse_extra',a,p,restore,off,' em seguida ')
    append('test',p+'_neg_init',a,'não '+on,{},[0],family='negation')
    append('test',p+'_neg_init',a,'não '+on,{p:'active'},[0],initial={p:'active'},family='negation')
    append('test',p+'_reset',a,off+' então '+lost,{p:'unknown'},[0,1],family='unknown_terminal')
    append('test',p+'_reset',a,lost+' então '+off,{p:'inactive'},[0,1],family='unknown_terminal')
    append('test',p+'_multi_three',a,on+' em seguida '+otheron+' em seguida '+off,{p:'inactive',other:'active'},[0,1,2],family='multi_relation')
    append('test',p+'_multi_three',a,off+' em seguida '+otheron+' em seguida '+on,{p:'active',other:'active'},[0,1,2],family='multi_relation')
    append('test',p+'_malformed',a,on+' depois ',None,None,family='unsupported_scope')
    append('test',p+'_malformed',a,on+' e '+off,None,None,family='unsupported_scope')
    append('test',p+'_modal',a,'pretende '+on,None,None,family='unsupported_scope')
    append('test',p+'_modal',a,on+' depois não não '+off,None,None,family='unsupported_scope')
# Positive paraphrase gaps; actual intended positive labels specified independently,
# but contract must abstain. Unsupported natural-language open forms.
paraphrases={
 'access':(2,['recebeu permissão vigente para ingressar','voltou a poder entrar','recuperou a liberdade de entrada','logrou autorização de ingresso']),
 'reserve':(2,['garantiu novamente o agendamento','ficou com a reserva em vigor','restaurou a marcação','assegurou a vaga reservada']),
 'ready':(1,['encontra-se em condições de iniciar','terminou de se preparar','atingiu a condição de prontidão','está em plenas condições de começar']),
 'trained':(1,['passou a dispor da habilitação','obteve qualificação profissional','voltou a estar habilitada','passou pelo percurso completo de formação'])}
for p,(a,texts) in paraphrases.items():
 for i,s in enumerate(texts):
    append('test',f'{p}_paraphrase_{i}',a,s,None,None,semantic=[p],family='lexical_gap')
# Explicit unknown/out-of-contract. No positive target asserted.
ood=[(2,'se receber autorização poderá entrar'),(2,'a reserva talvez seja confirmada'),(2,'alguém disse que havia uma reserva'),(2,'quis entrar mas não confirmou a situação'),(1,'se terminar o curso pode ser qualificada'),(1,'talvez fique pronta amanhã'),(1,'a pessoa sonhou que estava preparada'),(1,'quer iniciar a formação no próximo ano')]
for i,(a,s) in enumerate(ood):append('test',f'free_ood_{i}',a,s,None,None,family='unsupported_scope')
obj={'schema':1,'origin':'Cenários sintéticos originais E-016. Gabaritos de estados e índices cronológicos definidos antes da execução, sem consultar o parser.',
 'rows':rows}
(root/'data/temporal_pt_v1/corpus.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
from collections import Counter
for split in ('development','test'):
 rs=[r for r in rows if r['split']==split];print(split,len(rs),len({r['group'] for r in rs}),Counter(r['family'] for r in rs),sum(r['expected_terminal'] is not None for r in rs),sum(bool(r['semantic_labels']) for r in rs))
