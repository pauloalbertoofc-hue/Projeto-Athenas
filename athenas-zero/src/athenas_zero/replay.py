"""E-033 bounded Boolean circuit replay, relative to an operator-pinned model."""
from __future__ import annotations
from .contextual_function import canonical_word,ContextualFunctionProposer
from .formal_challenge import DOMAIN,read_reference,target_sha,propose as challenge_propose
from .implicit_scope import flat_tokens
from .portuguese import _digest
from .provenance import valid_id,valid_sha,plain_evidence
from .structured_scope import result

MAX_CIRCUITS=64
MAX_GATES=64
ARITY={'const0':0,'const1':0,'not':1,'and':2,'or':2,'xor':2,'nand':2}
MODES=('verify_declared','replay_only','reconcile')

def validate_circuit(circuit):
    if not isinstance(circuit,dict) or set(circuit)!={'word','gates','output'} or not isinstance(circuit['gates'],list) or len(circuit['gates'])>MAX_GATES or not valid_id(circuit['output']):raise ValueError('Invalid circuit schema')
    canonical_word(circuit['word']);available={'a','b'}
    for g in circuit['gates']:
        if not isinstance(g,dict) or set(g)!={'id','op','args'} or not valid_id(g['id']) or g['id'] in available or not isinstance(g['op'],str) or g['op'] not in ARITY or not isinstance(g['args'],list) or len(g['args'])!=ARITY[g['op']] or any(not valid_id(x) or x not in available for x in g['args']):raise ValueError('Invalid circuit gate or dependency')
        available.add(g['id'])
    if circuit['output'] not in available:raise ValueError('Invalid circuit output')
    return circuit

def evaluate_circuit(circuit,a,b):
    validate_circuit(circuit)
    if any(type(x) is not int or x not in (0,1) for x in (a,b)):raise ValueError('Invalid circuit input')
    values={'a':a,'b':b}
    for g in circuit['gates']:
        op=g['op'];v=[values[x] for x in g['args']]
        if op=='const0':y=0
        elif op=='const1':y=1
        elif op=='not':y=1-v[0]
        elif op=='and':y=v[0]&v[1]
        elif op=='or':y=v[0]|v[1]
        elif op=='xor':y=v[0]^v[1]
        else:y=1-(v[0]&v[1])
        values[g['id']]=y
    return values[circuit['output']]

def read_program(program,pin,text):
    if not valid_sha(pin):raise ValueError('Invalid program pin')
    if not isinstance(program,dict) or set(program)!={'schema','kind','target_sha256','circuits'} or type(program['schema']) is not int or program['schema']!=1 or program['kind']!='boolean_circuit_reference' or not valid_sha(program['target_sha256']) or not isinstance(program['circuits'],list) or len(program['circuits'])>MAX_CIRCUITS:raise ValueError('Invalid program schema')
    circuits={}
    for c in program['circuits']:
        validate_circuit(c);w=c['word']
        if w in circuits:raise ValueError('Duplicate circuit word')
        circuits[w]=c
    if _digest(program)!=pin:raise ValueError('Program pin mismatch')
    if program['target_sha256']!=target_sha(text) or set(circuits)-set(flat_tokens(text)):raise ValueError('Program target mismatch')
    return circuits

def reproduce(program,pin,text,reference,reference_pin,required=()):
    circuits=read_program(program,pin,text);declared=read_reference(reference,reference_pin,text)
    needed=set(required)|set(declared)|set(circuits)
    if any(canonical_word(w)!=w or w not in flat_tokens(text) for w in needed):raise ValueError('Invalid required circuit word')
    missing=sorted(needed-circuits.keys());checks=[];observations=[]
    for w,c in sorted(circuits.items()):
        values={(a,b):evaluate_circuit(c,a,b) for a,b in DOMAIN};obs=declared.get(w,[])
        divergences=[{'a':a,'b':b,'declared':y,'reproduced':values[a,b]} for a,b,y in sorted(set(obs)) if values[a,b]!=y]
        checks.append({'word':w,'declared_distinct_inputs':len({(a,b) for a,b,_ in obs}),'declared_count':len(obs),'reproduced_inputs':len(values),'missing_declared_inputs':[list(x) for x in DOMAIN if x not in {(a,b) for a,b,_ in obs}], 'divergences':divergences,'gate_count':len(c['gates'])})
        observations.extend({'word':w,'a':a,'b':b,'observed':values[a,b]} for a,b in DOMAIN)
    replay={'schema':1,'kind':'boolean_modifier_probe','target_sha256':target_sha(text),'observations':observations}
    return replay,{'program_sha256':pin,'declared_reference_sha256':reference_pin,'replayed_reference_sha256':_digest(replay),'missing_circuits':missing,'checks':checks,'reconciliation_passed':not missing and all(not c['divergences'] for c in checks),'program_grounding_verified':False,'event_truth_verified':False,'tree_verified':False,'reproduced_observations':observations}

def propose(model,grammar,contract,text,packet,registry,registry_pin,reference,reference_pin,program,program_pin,mode='reconcile'):
    if not isinstance(model,ContextualFunctionProposer) or mode not in MODES:raise ValueError('Invalid replay mode/model')
    plain=plain_evidence(packet)
    required={x['word'] for x in plain['contexts']+plain['pairs']}&set(flat_tokens(text))
    replay,diag=reproduce(program,program_pin,text,reference,reference_pin,required)
    use=reference if mode=='verify_declared' else replay
    pin=reference_pin if mode=='verify_declared' else _digest(replay)
    out=challenge_propose(model,grammar,contract,text,packet,registry,registry_pin,use,pin)
    blocked=bool(diag['missing_circuits']) or (mode!='replay_only' and not diag['reconciliation_passed'])
    diag['mode']=mode;diag['verified_reproduced_functions']=False
    if blocked:
        diag['status']='replay_rejected'
        # Suppress candidates and any upstream positive verification flag.
        out={**out,**result(tuple(out['tokens']),(),'replay_rejected',source='replay')}
        out['formal_challenge']={**out['formal_challenge'],'status':'replay_rejected','verified_challenged_functions':False}
    elif not out['signatures']:diag['status']='upstream_or_function_refusal'
    elif out['formal_challenge']['verified_challenged_functions']:
        diag['verified_reproduced_functions']=True;diag['status']='functions_reproduced_relative_to_program'
    else:diag['status']='prior_proposal_not_reproduced'
    return {**out,'scope':'experimental_replay_proposal_only','replay':diag}
