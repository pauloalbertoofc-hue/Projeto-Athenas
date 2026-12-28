"""E-029: learned modifier function, explicit scope, independent literal critic.

Controlled grammar only. Unknown lexical functions do not license erasure.
The optional prefix probe is a selective morphological hypothesis, not meaning.
"""
from __future__ import annotations
from collections import defaultdict,Counter
from dataclasses import dataclass
from .constituent_scope import LicenseTable, LABELS, MAX_SUPPORT, constituent_key, modifier, forest
from .factor_scope import ARTICLES,RELATIONS
from .implicit_scope import CONNECTORS,MAX_SPAN,declared_roles,flat_tokens,valid_role
from .operator_scope import ScopeError
from .portuguese import _digest
from .structured_scope import declared_result,result

CLASSES=('neutral','possible','negate','other')
POLICIES=('exact','prefix')
MAX_MODIFIERS=2048

@dataclass(frozen=True,slots=True)
class ModifierLexicon:
    entries:tuple[tuple[str,str,int],...]
    def __post_init__(self):
        if not isinstance(self.entries,tuple) or not 1<=len(self.entries)<=MAX_MODIFIERS:raise ValueError('Invalid modifier lexicon')
        for item in self.entries:
            if not isinstance(item,tuple) or len(item)!=3:raise ValueError('Invalid modifier entry')
            w,k,n=item
            if (not isinstance(w,str) or not w.isalpha() or len(w)>100 or w in CONNECTORS or k not in CLASSES
                    or type(n) is not int or not 1<=n<=MAX_SUPPORT):raise ValueError('Invalid modifier entry')
        if tuple(sorted(self.entries))!=self.entries or len({(w,k) for w,k,_ in self.entries})!=len(self.entries):
            raise ValueError('Unsorted/duplicate modifier entries')
    @classmethod
    def fit(cls,rows):
        groups=defaultdict(set)
        for r,t,_ in rows:
            for i,k in r['modifiers']:
                groups[t[i],k].add(r['group'])
        return cls(tuple(sorted((w,k,len(gs)) for (w,k),gs in groups.items())))
    def to_object(self):return {'schema':1,'kind':'functional_modifier_lexicon','entries':[list(x) for x in self.entries]}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={'schema','kind','entries'} or type(o['schema']) is not int or o['schema']!=1 or o['kind']!='functional_modifier_lexicon' or not isinstance(o['entries'],list) or any(not isinstance(x,list) or len(x)!=3 for x in o['entries']):raise ValueError('Invalid modifier schema')
        return cls(tuple(tuple(x) for x in o['entries']))
    def classify(self,w,policy='exact',minimum=1):
        if policy not in POLICIES or type(minimum) is not int or not 1<=minimum<=MAX_SUPPORT:raise ValueError('Invalid modifier policy')
        observed=[(k,n) for a,k,n in self.entries if a==w]
        if observed:
            # Conflicting evidence abstains rather than being erased by a majority.
            return (observed[0][0],'exact') if len(observed)==1 and observed[0][1]>=minimum else ('unknown','conflict_or_low_support')
        if not modifier(w):return ('unmarked','none')
        if policy=='prefix':
            # Most specific supported stem prefix; at least two DISTINCT observed
            # surfaces with unanimous class, regardless of frequency.
            for size in (6,5,4):
                stem=w[:-5]
                if len(stem)<size:continue
                evidence=[(a,k,n) for a,k,n in self.entries if modifier(a) and len(a[:-5])>=size and a[:-5][:size]==stem[:size]]
                if len({a for a,k,n in evidence})<2:continue
                if len({k for a,k,n in evidence})!=1 or any(n<minimum for a,k,n in evidence):return ('unknown','prefix_conflict_or_low_support')
                return (evidence[0][1],'prefix')
        return ('unknown','no_evidence')


def functional_key(words,role,lexicon,policy='exact',minimum=1):
    if not isinstance(words,tuple) or not 1<=len(words)<=MAX_SPAN or role not in LABELS or any(not isinstance(w,str) or not w.isalpha() or w in CONNECTORS for w in words):return None
    labels=[lexicon.classify(w,policy,minimum)[0] for w in words]
    # Functional prefix is a real one-word operator, NOT part of an event.
    if len(words)==1 and labels[0] in ('possible','negate'):
        return ('@function:'+role,) if labels[0]==role else None
    if labels[0]!='unmarked':return None
    if role=='event':
        if len(words)<5 or any(k!='unmarked' for k in labels[-4:]):return None
        front=words[:-4];fl=labels[:-4];tail=words[-4:]
    else:front=words;fl=labels;tail=()
    kept=[];run=0
    for w,k in zip(front,fl):
        if k=='neutral':
            if not kept or kept[-1] in ARTICLES|RELATIONS|{'que','possível'}:return None
            run+=1
            if run>2:return None
        elif k=='unmarked':kept.append(w);run=0
        else:return None
    # No unclassified -mente survives: only learned neutral evidence licenses deletion.
    return constituent_key(tuple(kept)+tail,role,'invariant')


def literal_key(words,role):
    # Independent direct evidence: retain modifiers inside any positive span,
    # and retain each explicit operator surface. No modifier class annotations.
    if len(words)==1 and role in ('possible','negate') and valid_role(words,role):return ('@surface:'+words[0],)
    return constituent_key(words,role,'literal')


def fit_table(rows,key,mode):
    support=defaultdict(set)
    for r,t,g in rows:
        if r['declared_control']:continue
        for (i,j),roles in g.items():
            for role in roles:
                k=key(t[i:j],role)
                if k is not None:support[role,k].add(r['group'])
    return LicenseTable(mode,tuple(sorted((r,k,len(gs)) for (r,k),gs in support.items())))


def keyed_roles(tokens,declared,table,key,minimum):
    if type(minimum) is not int or not 1<=minimum<=MAX_SUPPORT:raise ValueError('Invalid role threshold')
    counts={(r,k):n for r,k,n in table.entries};out={}
    for i in range(len(tokens)):
        for j in range(i+1,min(len(tokens),i+MAX_SPAN)+1):
            w=tokens[i:j]
            if w[-1] in CONNECTORS:break
            rs=declared.get(w)
            if not rs:rs=tuple(r for r in LABELS if valid_role(w,r) and counts.get((r,key(w,r)),0)>=minimum)
            if rs:out[i,j]=rs
    return out


def functional_roles(tokens,declared,table,lexicon,policy,minimum,modifier_minimum):
    # Cache each (span,role) only within this call; token classification is cheap.
    return keyed_roles(tokens,declared,table,lambda w,r:functional_key(w,r,lexicon,policy,modifier_minimum),minimum)


def literal_roles(tokens,declared,table,minimum):return keyed_roles(tokens,declared,table,literal_key,minimum)


def compare_forest(tokens,declared,candidate,table,minimum):
    trees,groups,ops,why=forest(tokens,literal_roles(tokens,declared,table,minimum))
    expected={t.signature for t in trees};actual=tuple(candidate)
    return bool(expected and len(actual)==len(set(actual)) and expected==set(actual)),len(trees),ops,why

@dataclass(frozen=True,slots=True)
class FunctionalScopeProposer:
    lexicon:ModifierLexicon
    generator:LicenseTable
    critic:LicenseTable
    policy:str
    minimum:int
    modifier_minimum:int
    critic_minimum:int
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.lexicon,ModifierLexicon) or not isinstance(self.generator,LicenseTable) or self.generator.mode!='invariant'
                or not isinstance(self.critic,LicenseTable) or self.critic.mode!='literal' or self.policy not in POLICIES
                or any(type(n) is not int or not 1<=n<=MAX_SUPPORT for n in (self.minimum,self.modifier_minimum,self.critic_minimum))
                or not isinstance(self.grammar_sha256,str) or len(self.grammar_sha256)!=64 or any(c not in '0123456789abcdef' for c in self.grammar_sha256)):
            raise ValueError('Invalid functional scope checkpoint')
    def to_object(self):return {'schema':1,'kind':'functional_scope_proposer','lexicon':self.lexicon.to_object(),'generator':self.generator.to_object(),
        'critic':self.critic.to_object(),'policy':self.policy,'minimum':self.minimum,'modifier_minimum':self.modifier_minimum,'critic_minimum':self.critic_minimum,'grammar_sha256':self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={'schema','kind','lexicon','generator','critic','policy','minimum','modifier_minimum','critic_minimum','grammar_sha256'} or type(o['schema']) is not int or o['schema']!=1 or o['kind']!='functional_scope_proposer':raise ValueError('Invalid functional checkpoint schema')
        return cls(ModifierLexicon.from_object(o['lexicon']),LicenseTable.from_object(o['generator']),LicenseTable.from_object(o['critic']),o['policy'],o['minimum'],o['modifier_minimum'],o['critic_minimum'],o['grammar_sha256'])
    def propose(self,grammar,contract,text):
        declared=declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError('Functional grammar mismatch')
        diag={'modifier_evidence':[],'generator_operations':None,'critic_operations':None,'critic_trees':None,'critic_agrees':None}
        try:
            t=flat_tokens(text);known=declared_result(t,declared)
            if known['signatures'] or known['reason']!='no_complete_parse':res=known
            else:
                for i,w in enumerate(t):
                    k,origin=self.lexicon.classify(w,self.policy,self.modifier_minimum)
                    if k!='unmarked':diag['modifier_evidence'].append({'index':i,'class':k,'source':origin})
                rr=functional_roles(t,declared,self.generator,self.lexicon,self.policy,self.minimum,self.modifier_minimum)
                trees,groups,ops,why=forest(t,rr);diag['generator_operations']=ops
                if trees:
                    ok,n,cops,cwhy=compare_forest(t,declared,[x.signature for x in trees],self.critic,self.critic_minimum)
                    diag.update(critic_operations=cops,critic_trees=n,critic_agrees=ok)
                    res=result(t,trees if ok else (),None if ok else (cwhy if cwhy not in (None,'no_complete_parse') else 'functional_disagreement'),source='functional',envelope_count=len(trees),group_count=len(groups))
                else:res=result(t,(),why,source='functional')
        except ScopeError as e:
            t=();res=result(t,(),str(e),source='functional')
        return {'scope':'experimental_functional_scope_proposal_only','tokens':list(t),**res,**diag}
