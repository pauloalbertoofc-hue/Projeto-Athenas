"""E-030 evidence-conditioned lexical transfer, not language-free inference.
Separate learned masked context classifier and aligned paraphrase witness path.
No persistent learning, external retrieval, state execution or authority claim.
"""
from __future__ import annotations
from collections import Counter,defaultdict
from dataclasses import dataclass
from math import exp,log,isfinite
from .constituent_scope import LicenseTable,forest,MAX_SUPPORT,modifier
from .functional_scope import ModifierLexicon,CLASSES,functional_roles
from .implicit_scope import flat_tokens,declared_roles,CONNECTORS
from .operator_scope import ScopeError
from .portuguese import _digest
from .structured_scope import declared_result,result

MAX_WITNESSES=64;MAX_VOCAB=4096
MODES=('consensus','context','pairs','none')


def canonical_word(word):
    if not isinstance(word,str) or not word.isalpha() or len(word)>100 or word in CONNECTORS:raise ValueError('Invalid evidence word')
    if flat_tokens(word)!=(word,):raise ValueError('Evidence word must be normalized')
    return word


def mask_context(word,text):
    w=canonical_word(word);tokens=flat_tokens(text)
    if tokens.count(w)!=1:raise ValueError('Witness requires one occurrence of word')
    return tuple('@word' if x==w else x for x in tokens)


@dataclass(frozen=True,slots=True)
class ContextModel:
    """Categorical multinomial score on distinct discriminating context words."""
    docs:tuple[int,...]
    entries:tuple[tuple[str,tuple[int,...]],...]
    def __post_init__(self):
        if (not isinstance(self.docs,tuple) or len(self.docs)!=len(CLASSES) or any(type(n) is not int or not 1<=n<=MAX_SUPPORT for n in self.docs)
                or not isinstance(self.entries,tuple) or not 1<=len(self.entries)<=MAX_VOCAB):raise ValueError('Invalid contextual model')
        for e in self.entries:
            if not isinstance(e,tuple) or len(e)!=2:raise ValueError('Invalid contextual entry')
            w,counts=e
            if not isinstance(w,str) or not w.isalpha() or len(w)>100 or not isinstance(counts,tuple) or len(counts)!=len(CLASSES) or any(type(n) is not int or not 0<=n<=d for n,d in zip(counts,self.docs)) or len(set(counts))<2:raise ValueError('Invalid context count')
        if tuple(sorted(self.entries))!=self.entries or len({w for w,c in self.entries})!=len(self.entries):raise ValueError('Duplicate contextual entries')
    @classmethod
    def fit(cls,examples):
        docs=Counter();counts=defaultdict(Counter);seen={}
        for e in examples:
            k=e['label'];m=mask_context(e['word'],e['text'])
            if k not in CLASSES or seen.setdefault(m,k)!=k:raise ValueError('Conflicting context labels')
            if seen.get(m)==k and (k,m) in docs:continue
            docs[k,m]=1;docs[k]+=1
            for w in set(m)-{'@word'}:counts[w][k]+=1
        entries=[]
        for w,v in counts.items():
            c=tuple(v[k] for k in CLASSES)
            if len(set(c))>1:entries.append((w,c))
        return cls(tuple(docs[k] for k in CLASSES),tuple(sorted(entries)))
    def to_object(self):return {'schema':1,'kind':'masked_context_nb','docs':list(self.docs),'entries':[[w,list(c)] for w,c in self.entries]}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={'schema','kind','docs','entries'} or type(o['schema']) is not int or o['schema']!=1 or o['kind']!='masked_context_nb' or not isinstance(o['docs'],list) or not isinstance(o['entries'],list) or any(not isinstance(e,list) or len(e)!=2 or not isinstance(e[1],list) for e in o['entries']):raise ValueError('Invalid context model schema')
        return cls(tuple(o['docs']),tuple((w,tuple(c)) for w,c in o['entries']))
    def classify(self,word,text,threshold):
        if type(threshold) not in (int,float) or not isfinite(threshold) or not .25<threshold<=1:raise ValueError('Invalid context threshold')
        m=mask_context(word,text);lookup=dict(self.entries);features=sorted(set(m)&lookup.keys())
        if len(features)<2:return None,len(features)
        totals=[sum(c[i] for w,c in self.entries)+len(self.entries) for i in range(len(CLASSES))]
        # Equal class prior: unknown cue words cannot bias the score.
        logits=[sum(log((lookup[w][i]+1)/totals[i]) for w in features) for i in range(len(CLASSES))]
        mx=max(logits);p=[exp(v-mx) for v in logits];z=sum(p);p=[v/z for v in p];order=sorted(range(len(p)),key=lambda i:-p[i]);top=order[0]
        return (CLASSES[top] if p[top]>=threshold and p[top]>p[order[1]] else None),len(features)


def validate_evidence(obj):
    if not isinstance(obj,dict) or set(obj)!={'schema','contexts','pairs'} or type(obj['schema']) is not int or obj['schema']!=1 or not isinstance(obj['contexts'],list) or not isinstance(obj['pairs'],list) or len(obj['contexts'])+len(obj['pairs'])>MAX_WITNESSES:raise ValueError('Invalid evidence envelope')
    for e in obj['contexts']:
        if not isinstance(e,dict) or set(e)!={'word','text'}:raise ValueError('Invalid context witness')
        mask_context(e['word'],e['text'])
    for e in obj['pairs']:
        if not isinstance(e,dict) or set(e)!={'word','source','reference'}:raise ValueError('Invalid aligned witness')
        mask_context(e['word'],e['source']);flat_tokens(e['reference'])
    return obj


def context_evidence(word,items,model,threshold,target):
    seen={}
    for e in items:
        if e['word']!=word:continue
        src=flat_tokens(e['text'])
        if src==target:return None,'target_reused',0
        m=mask_context(word,e['text']);k,n=model.classify(word,e['text'],threshold);seen[m]=k
    kinds=set(seen.values())
    if len(seen)<2:return None,'insufficient_distinct_contexts',len(seen)
    if None in kinds or len(kinds)!=1:return None,'context_conflict_or_uncertain',len(seen)
    return next(iter(kinds)),'context_consensus',len(seen)


def pair_evidence(word,items,anchors,minimum,target):
    seen={};classes=set();used=set()
    for e in items:
        if e['word']!=word:continue
        a=flat_tokens(e['source']);b=flat_tokens(e['reference']);i=a.index(word)
        if a==target or b==target:return None,'target_reused',0
        if len(a)!=len(b) or a[:i]!=b[:i] or a[i+1:]!=b[i+1:] or b[i]==word:return None,'unaligned_pair',0
        k,_=anchors.classify(b[i],'exact',minimum)
        if k not in CLASSES:return None,'unknown_anchor',0
        m=mask_context(word,e['source']);seen.setdefault(m,set()).add(b[i]);classes.add(k);used.add(b[i])
    if len(seen)<2 or len(used)<2:return None,'insufficient_distinct_pairs',len(seen)
    if len(classes)!=1:return None,'pair_conflict',len(seen)
    return next(iter(classes)),'aligned_consensus',len(seen)


def augment(base,words,items,resolve,minimum):
    entries=list(base.entries);diag=[];blocked=False
    supplied={e['word'] for e in items}
    for w in sorted(set(words)&supplied):
        k,reason,count=resolve(w);old,_=base.classify(w,'exact',minimum)
        if old in CLASSES:
            # Never overwrite previously learned meaning with a witness.
            if k!=old:blocked=True
        elif k in CLASSES:
            if any(a==w for a,_,_ in base.entries):blocked=True
            else:entries.append((w,k,minimum))
        diag.append({'word':w,'class':k,'reason':reason,'distinct_witnesses':count})
    return ModifierLexicon(tuple(sorted(entries))),diag,blocked

@dataclass(frozen=True,slots=True)
class ContextualFunctionProposer:
    context:ContextModel
    gen_lexicon:ModifierLexicon
    critic_lexicon:ModifierLexicon
    generator:LicenseTable
    critic:LicenseTable
    threshold:float
    minimum:int
    critic_minimum:int
    modifier_minimum:int
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.context,ContextModel) or not isinstance(self.gen_lexicon,ModifierLexicon) or not isinstance(self.critic_lexicon,ModifierLexicon)
             or not isinstance(self.generator,LicenseTable) or not isinstance(self.critic,LicenseTable) or self.generator.mode!='invariant' or self.critic.mode!='invariant'
             or type(self.threshold) not in (int,float) or not isfinite(self.threshold) or not .25<self.threshold<=1
             or any(type(x) is not int or not 1<=x<=MAX_SUPPORT for x in (self.minimum,self.critic_minimum,self.modifier_minimum))
             or not isinstance(self.grammar_sha256,str) or len(self.grammar_sha256)!=64 or any(c not in '0123456789abcdef' for c in self.grammar_sha256)):raise ValueError('Invalid contextual function checkpoint')
    def to_object(self):
        return {'schema':1,'kind':'contextual_function_proposer','context':self.context.to_object(),'gen_lexicon':self.gen_lexicon.to_object(),'critic_lexicon':self.critic_lexicon.to_object(),
                'generator':self.generator.to_object(),'critic':self.critic.to_object(),'threshold':self.threshold,'minimum':self.minimum,'critic_minimum':self.critic_minimum,'modifier_minimum':self.modifier_minimum,'grammar_sha256':self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={'schema','kind','context','gen_lexicon','critic_lexicon','generator','critic','threshold','minimum','critic_minimum','modifier_minimum','grammar_sha256'} or type(o['schema']) is not int or o['schema']!=1 or o['kind']!='contextual_function_proposer':raise ValueError('Invalid contextual checkpoint schema')
        return cls(ContextModel.from_object(o['context']),ModifierLexicon.from_object(o['gen_lexicon']),ModifierLexicon.from_object(o['critic_lexicon']),LicenseTable.from_object(o['generator']),LicenseTable.from_object(o['critic']),o['threshold'],o['minimum'],o['critic_minimum'],o['modifier_minimum'],o['grammar_sha256'])
    def propose(self,grammar,contract,text,evidence,mode='consensus'):
        if mode not in MODES:raise ValueError('Invalid diagnostic mode')
        declared=declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError('Contextual grammar mismatch')
        obj=validate_evidence(evidence);diag={'context_evidence':[],'pair_evidence':[],'critic_agrees':None,'generator_operations':None,'critic_operations':None,'needs_evidence':[]}
        try:
            t=flat_tokens(text);known=declared_result(t,declared)
            if known['signatures'] or known['reason']!='no_complete_parse':res=known
            else:
                ci=obj['contexts'] if mode in ('consensus','context') else [];pi=obj['pairs'] if mode in ('consensus','pairs') else []
                gl,gd,gb=augment(self.gen_lexicon,t,ci,lambda w:context_evidence(w,ci,self.context,self.threshold,t),self.modifier_minimum)
                cl,cd,cb=augment(self.critic_lexicon,t,pi,lambda w:pair_evidence(w,pi,self.critic_lexicon,self.modifier_minimum,t),self.modifier_minimum)
                diag['context_evidence']=gd;diag['pair_evidence']=cd
                # Only report candidate modifiers, not arbitrary unrecognized nouns.
                candidates={w for w in t if modifier(w)}|({e['word'] for e in ci+pi}&set(t))
                diag['needs_evidence']=sorted(w for w in candidates if (mode!='pairs' and gl.classify(w,'exact',self.modifier_minimum)[0] not in CLASSES) or (mode!='context' and cl.classify(w,'exact',self.modifier_minimum)[0] not in CLASSES))
                if gb or cb:res=result(t,(),'contradictory_known_function',source='contextual_function')
                else:
                    gr=functional_roles(t,declared,self.generator,gl,'exact',self.minimum,self.modifier_minimum) if mode!='pairs' else {}
                    cr=functional_roles(t,declared,self.critic,cl,'exact',self.critic_minimum,self.modifier_minimum) if mode!='context' else {}
                    gg=forest(t,gr) if mode!='pairs' else ((),(),None,None)
                    cc=forest(t,cr) if mode!='context' else ((),(),None,None)
                    diag['generator_operations']=gg[2];diag['critic_operations']=cc[2]
                    if mode=='context':use=gg
                    elif mode=='pairs':use=cc
                    else:
                        a={x.signature for x in gg[0]};b={x.signature for x in cc[0]};ok=bool(a and a==b)
                        diag['critic_agrees']=ok if a or b else None
                        use=gg if ok else ((),(),None,'evidence_disagreement' if a or b else (gg[3] or cc[3]))
                    trees,groups,_,why=use;res=result(t,trees,why,source='contextual_function',envelope_count=len(trees),group_count=len(groups))
        except ScopeError as e:
            t=();res=result(t,(),str(e),source='contextual_function')
        return {'scope':'experimental_contextual_function_proposal_only','tokens':list(t),**res,**diag}
