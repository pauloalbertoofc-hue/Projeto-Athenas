"""E-031: local, pinned evidence provenance. Integrity is not factual truth."""
from __future__ import annotations
from collections import defaultdict
import re
from .contextual_function import ContextualFunctionProposer,validate_evidence,MAX_WITNESSES
from .portuguese import _digest
from .implicit_scope import flat_tokens,declared_roles
from .operator_scope import ScopeError
from .structured_scope import result

MAX_SOURCES=512
MAX_RECORDS=1024
MAX_PARENTS=16
EMPTY={'schema':1,'contexts':[],'pairs':[]}
MODES=('integrity','trust','independent')
ID=re.compile(r'[A-Za-z0-9_-]{1,96}',re.ASCII)
SHA=re.compile(r'[0-9a-f]{64}',re.ASCII)

def valid_id(v):return isinstance(v,str) and ID.fullmatch(v) is not None
def valid_sha(v):return isinstance(v,str) and SHA.fullmatch(v) is not None

def witness_sha(channel,witness):
    if channel not in ('contexts','pairs'):raise ValueError('Invalid witness channel')
    validate_evidence({'schema':1,'contexts':[witness] if channel=='contexts' else [],'pairs':[witness] if channel=='pairs' else []})
    return _digest({'channel':channel,'witness':witness})

def read_registry(obj,pin):
    """The expected pin MUST come from the operator, not from the evidence."""
    if not valid_sha(pin):raise ValueError('Invalid registry pin')
    if not isinstance(obj,dict) or set(obj)!={'schema','sources','records'} or type(obj['schema']) is not int or obj['schema']!=1:raise ValueError('Invalid registry schema')
    if not isinstance(obj['sources'],list) or len(obj['sources'])>MAX_SOURCES or not isinstance(obj['records'],list) or len(obj['records'])>MAX_RECORDS:raise ValueError('Registry bounds')
    sources={}
    for x in obj['sources']:
        if not isinstance(x,dict) or set(x)!={'id','parents','trust'} or not valid_id(x['id']) or x['id'] in sources or not isinstance(x['parents'],list) or len(x['parents'])>MAX_PARENTS or any(not valid_id(p) for p in x['parents']) or len(set(x['parents']))!=len(x['parents']):raise ValueError('Invalid source')
        if x['trust'] not in (('derived',) if x['parents'] else ('authorized','unverified','revoked')):raise ValueError('Invalid source trust')
        sources[x['id']]=x
    # Iterative topological traversal: deterministic, bounded, no recursive cycles.
    roots={};pending=set(sources)
    if any(p not in sources for x in sources.values() for p in x['parents']):raise ValueError('Unknown parent')
    while pending:
        ready=sorted(s for s in pending if all(p in roots for p in sources[s]['parents']))
        if not ready:raise ValueError('Cyclic provenance')
        for s in ready:
            ps=sources[s]['parents']
            roots[s]=frozenset().union(*(roots[p] for p in ps)) if ps else frozenset((s,))
            pending.remove(s)
    records={}
    for x in obj['records']:
        if not isinstance(x,dict) or set(x)!={'id','source','sha256'} or not valid_id(x['id']) or x['id'] in records or not valid_id(x['source']) or x['source'] not in sources or not valid_sha(x['sha256']):raise ValueError('Invalid record')
        records[x['id']]=x
    if _digest(obj)!=pin:raise ValueError('Registry pin mismatch')
    return sources,roots,records

def plain_evidence(packet):
    if not isinstance(packet,dict) or set(packet)!={'schema','contexts','pairs'} or type(packet['schema']) is not int or packet['schema']!=1 or not isinstance(packet['contexts'],list) or not isinstance(packet['pairs'],list) or len(packet['contexts'])+len(packet['pairs'])>MAX_WITNESSES:raise ValueError('Invalid provenance packet')
    plain={'schema':1,'contexts':[],'pairs':[]}
    for channel in ('contexts','pairs'):
        for x in packet[channel]:
            if not isinstance(x,dict) or set(x)!={'record','witness'} or not valid_id(x['record']):raise ValueError('Invalid recorded witness')
            plain[channel].append(x['witness'])
    return validate_evidence(plain)

def audit(packet,registry,pin,mode='independent'):
    if mode not in MODES:raise ValueError('Invalid audit mode')
    plain=plain_evidence(packet)
    sources,roots,records=read_registry(registry,pin)
    by_word=defaultdict(list);issues=[];details=[];used=set()
    for channel in ('contexts','pairs'):
        for x in packet[channel]:
            rid=x['record'];w=x['witness'];rec=records.get(rid)
            if rid in used:issues.append({'record':rid,'reason':'duplicate_record'})
            used.add(rid)
            if rec is None:issues.append({'record':rid,'reason':'unknown_record'});continue
            if witness_sha(channel,w)!=rec['sha256']:issues.append({'record':rid,'reason':'witness_digest_mismatch'});continue
            rs=roots[rec['source']]
            details.append({'record':rid,'word':w['word'],'channel':channel,'source':rec['source'],'roots':sorted(rs),'all_authorized':all(sources[r]['trust']=='authorized' for r in rs)})
            if mode!='integrity' and not details[-1]['all_authorized']:issues.append({'record':rid,'reason':'unauthorized_root'})
            if mode=='independent':
                for previous,other in by_word[w['word']]:
                    shared=rs&other
                    if shared:issues.append({'record':rid,'other_record':previous,'reason':'shared_lineage','roots':sorted(shared)})
            by_word[w['word']].append((rid,rs))
    return plain,{'passed':not issues,'mode':mode,'registry_sha256':pin,'records':details,'issues':issues,'truth_verified':False}

def propose(model,grammar,contract,text,packet,registry,pin,mode='independent'):
    if not isinstance(model,ContextualFunctionProposer):raise ValueError('Invalid E-030 model')
    plain,report=audit(packet,registry,pin,mode)
    if report['passed']:
        out=model.propose(grammar,contract,text,plain)
    else:
        # Fail closed before constructing a candidate. Still check grammar/contract identity.
        declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=model.grammar_sha256:raise ValueError('Contextual grammar mismatch')
        try:t=flat_tokens(text)
        except ScopeError:t=()
        out={'tokens':list(t),**result(t,(),'provenance_rejected',source='provenance'),'context_evidence':[],'pair_evidence':[],'critic_agrees':None,'generator_operations':None,'critic_operations':None,'needs_evidence':[]}
    return {**out,'scope':'experimental_provenance_proposal_only','provenance':report}
