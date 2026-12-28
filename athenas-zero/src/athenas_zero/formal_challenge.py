"""E-032 finite truth-table challenge of lexical functions, not truth of events."""
from __future__ import annotations
from collections import defaultdict
from itertools import product
from .contextual_function import canonical_word,ContextualFunctionProposer
from .functional_scope import CLASSES
from .implicit_scope import flat_tokens
from .portuguese import _digest
from .provenance import propose as provenance_propose,valid_sha,plain_evidence
from .structured_scope import result

DOMAIN=tuple(product((0,1),repeat=2))
MAX_OBSERVATIONS=256
MODES=('no_refutation','unique','exhaustive')

def target_sha(text):
    return _digest(list(flat_tokens(text)))

def response(kind,a,b):
    """Four stipulated Boolean functions; other is only an abstract conjunction."""
    if kind not in CLASSES or any(type(x) is not int or x not in (0,1) for x in (a,b)):raise ValueError('Invalid truth-table input')
    if kind=='neutral':return a
    if kind=='possible':return int(bool(a or b))
    if kind=='negate':return 1-a
    return int(bool(a and b))

def read_reference(ref,pin,text):
    if not valid_sha(pin):raise ValueError('Invalid reference pin')
    if not isinstance(ref,dict) or set(ref)!={'schema','kind','target_sha256','observations'} or type(ref['schema']) is not int or ref['schema']!=1 or ref['kind']!='boolean_modifier_probe' or not valid_sha(ref['target_sha256']) or not isinstance(ref['observations'],list) or len(ref['observations'])>MAX_OBSERVATIONS:raise ValueError('Invalid reference schema')
    rows=defaultdict(list)
    for row in ref['observations']:
        if not isinstance(row,dict) or set(row)!={'word','a','b','observed'} or any(type(row[k]) is not int or row[k] not in (0,1) for k in ('a','b','observed')):raise ValueError('Invalid reference observation')
        w=canonical_word(row['word']);rows[w].append((row['a'],row['b'],row['observed']))
    if _digest(ref)!=pin:raise ValueError('Reference pin mismatch')
    tokens=flat_tokens(text)
    if target_sha(text)!=ref['target_sha256'] or set(rows)-set(tokens):raise ValueError('Reference target mismatch')
    return rows

def challenge(word,kind,observations,mode='exhaustive'):
    canonical_word(word)
    if kind not in CLASSES or mode not in MODES:raise ValueError('Invalid challenge hypothesis')
    if not isinstance(observations,(list,tuple)) or len(observations)>MAX_OBSERVATIONS or any(not isinstance(o,(list,tuple)) or len(o)!=3 or any(type(x) is not int or x not in (0,1) for x in o) for o in observations):raise ValueError('Invalid challenge observation')
    by=defaultdict(set)
    for a,b,y in observations:by[a,b].add(y)
    consistent=all(len(v)==1 for v in by.values())
    candidates=[k for k in CLASSES if all(response(k,a,b) in ys and len(ys)==1 for (a,b),ys in by.items())]
    counter=[{'a':a,'b':b,'expected':response(kind,a,b),'observed':y} for (a,b),ys in sorted(by.items()) for y in sorted(ys) if y!=response(kind,a,b)]
    complete=set(by)==set(DOMAIN)
    if not consistent:status='inconsistent_reference'
    elif not candidates:status='outside_function_family'
    elif kind not in candidates:status='refuted'
    elif not by:status='no_observations'
    elif len(candidates)>1:status='underdetermined'
    elif not complete:status='identified_partial'
    else:status='verified_finite_function'
    allowed=consistent and kind in candidates and (mode=='no_refutation' or (candidates==[kind] and (mode=='unique' or complete)))
    return {'word':word,'hypothesis':kind,'status':status,'allowed':allowed,'compatible_classes':candidates,'distinct_inputs':len(by),'complete':complete,'counterexamples':counter}

def propose(model,grammar,contract,text,packet,registry,registry_pin,reference,reference_pin,mode='exhaustive'):
    if not isinstance(model,ContextualFunctionProposer) or mode not in MODES:raise ValueError('Invalid challenge mode/model')
    rows=read_reference(reference,reference_pin,text)
    out=provenance_propose(model,grammar,contract,text,packet,registry,registry_pin)
    diag={'mode':mode,'domain':'stipulated_boolean_functions_v1','reference_sha256':reference_pin,'checks':[],'status':'upstream_refusal','verified_challenged_functions':False,'reference_truth_verified':False,'event_truth_verified':False,'tree_verified':False}
    if out['signatures']:
        ci={x['word']:x['class'] for x in out['context_evidence']};pi={x['word']:x['class'] for x in out['pair_evidence']}
        plain=plain_evidence(packet)
        words=sorted({e['word'] for e in plain['contexts']+plain['pairs']}&set(out['tokens']))
        # Also validate an explicitly challenged known modifier, without treating
        # known or declared proposals with no claims as formally verified.
        words=sorted(set(words)|set(rows));blocked=False
        for word in words:
            a=ci.get(word);b=pi.get(word)
            if word not in ci and word not in pi:
                a=model.gen_lexicon.classify(word,'exact',model.modifier_minimum)[0]
                b=model.critic_lexicon.classify(word,'exact',model.modifier_minimum)[0]
            if a not in CLASSES or a!=b:
                diag['checks'].append({'word':word,'status':'unconfirmed_hypothesis','allowed':False});blocked=True;continue
            d=challenge(word,a,rows.get(word,[]),mode);diag['checks'].append(d);blocked|=not d['allowed']
        if blocked:
            diag['status']='challenge_rejected'
            out={**out,**result(tuple(out['tokens']),(),'formal_challenge_rejected',source='formal_challenge')}
        elif words:
            exhaustive=all(x['status']=='verified_finite_function' for x in diag['checks'])
            diag['verified_challenged_functions']=exhaustive
            diag['status']='finite_functions_verified' if exhaustive else 'diagnostic_unverified'
        else:diag['status']='prior_proposal_not_formally_verified'
    return {**out,'scope':'experimental_formal_challenge_proposal_only','formal_challenge':diag}
