"""E-033 circuit bounds, full replay, declaration reconciliation and limits."""
import unittest
from copy import deepcopy
from athenas_zero.replay import validate_circuit,evaluate_circuit,read_program,reproduce,propose
from athenas_zero.formal_challenge import DOMAIN,target_sha
from athenas_zero.portuguese import _digest
from athenas_zero.provenance import EMPTY
from test_formal_challenge import reference,rows
from test_contextual_function import fixture,G,C,MOD,BASE
from test_provenance import setup_case

def gate(id,op,*args):return {'id':id,'op':op,'args':list(args)}
def circ(word='suavemente',gates=None,output='a'):return {'word':word,'gates':[] if gates is None else gates,'output':output}
def program(text=MOD,circuits=None):return {'schema':1,'kind':'boolean_circuit_reference','target_sha256':target_sha(text),'circuits':[circ()] if circuits is None else circuits}
def table(c):return [evaluate_circuit(c,a,b) for a,b in DOMAIN]

class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.p,self.reg=setup_case();self.ref=reference();self.prog=program()
    def run_proposal(self,mode='reconcile',text=MOD,packet=None):
        return propose(fixture(),G,C,text,self.p if packet is None else packet,self.reg,_digest(self.reg),self.ref,_digest(self.ref),self.prog,_digest(self.prog),mode)
    def do_replay(self,required=('suavemente',)):
        return reproduce(self.prog,_digest(self.prog),MOD,self.ref,_digest(self.ref),required)
    def test_input_a(self):self.assertEqual(table(circ()),[0,0,1,1])
    def test_input_b(self):self.assertEqual(table(circ(output='b')),[0,1,0,1])
    def test_constant0(self):self.assertEqual(table(circ(gates=[gate('g','const0')],output='g')),[0]*4)
    def test_constant1(self):self.assertEqual(table(circ(gates=[gate('g','const1')],output='g')),[1]*4)
    def test_not(self):self.assertEqual(table(circ(gates=[gate('g','not','a')],output='g')),[1,1,0,0])
    def test_and(self):self.assertEqual(table(circ(gates=[gate('g','and','a','b')],output='g')),[0,0,0,1])
    def test_or(self):self.assertEqual(table(circ(gates=[gate('g','or','a','b')],output='g')),[0,1,1,1])
    def test_xor(self):self.assertEqual(table(circ(gates=[gate('g','xor','a','b')],output='g')),[0,1,1,0])
    def test_nand(self):self.assertEqual(table(circ(gates=[gate('g','nand','a','b')],output='g')),[1,1,1,0])
    def test_composite_equivalence(self):
        c=circ(gates=[gate('c','not','a'),gate('d','not','b'),gate('e','nand','c','d')],output='e')
        self.assertEqual(table(c),[0,1,1,1])
    def test_all_sixteen_functions(self):
        for mask in range(16):
            nodes=[];terms=[]
            def add(op,*args):id='g'+str(len(nodes));nodes.append(gate(id,op,*args));return id
            for i,(a,b) in enumerate(DOMAIN):
                if mask>>i&1:terms.append(add('and','a' if a else add('not','a'),'b' if b else add('not','b')))
            output=terms[0] if terms else add('const0')
            for t in terms[1:]:output=add('or',output,t)
            self.assertEqual(table(circ(gates=nodes,output=output)),[(mask>>i)&1 for i in range(4)])
    def test_invalid_boolean_input(self):
        with self.assertRaises(ValueError):evaluate_circuit(circ(),True,0)
    def test_invalid_bit(self):
        with self.assertRaises(ValueError):evaluate_circuit(circ(),-1,0)
    def test_invalid_schema(self):
        c=circ();c['code']='a'
        with self.assertRaises(ValueError):validate_circuit(c)
    def test_unknown_op(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','python','a')],output='g'))
    def test_invalid_arity(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','and','a')],output='g'))
    def test_duplicate_id(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','not','a'),gate('g','not','b')],output='g'))
    def test_reserved_id(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('a','not','b')]))
    def test_self_cycle(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','not','g')],output='g'))
    def test_forward_reference(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','not','h'),gate('h','not','a')],output='g'))
    def test_missing_gate(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g','not','unknown')],output='g'))
    def test_invalid_output(self):
        with self.assertRaises(ValueError):validate_circuit(circ(output='unknown'))
    def test_gate_bound(self):
        with self.assertRaises(ValueError):validate_circuit(circ(gates=[gate('g'+str(i),'not','a') for i in range(65)]))
    def test_word_canonical(self):
        with self.assertRaises(ValueError):validate_circuit(circ(word='Suavemente'))
    def test_program_pin(self):
        with self.assertRaisesRegex(ValueError,'Program pin mismatch'):read_program(self.prog,'0'*64,MOD)
    def test_program_tamper(self):
        pin=_digest(self.prog);self.prog['circuits'][0]['output']='b'
        with self.assertRaisesRegex(ValueError,'Program pin mismatch'):read_program(self.prog,pin,MOD)
    def test_program_schema(self):
        self.prog['schema']=True
        with self.assertRaises(ValueError):read_program(self.prog,_digest(self.prog),MOD)
    def test_program_kind(self):
        self.prog['kind']='python'
        with self.assertRaises(ValueError):read_program(self.prog,_digest(self.prog),MOD)
    def test_program_duplicate_word(self):
        self.prog['circuits'].append(circ())
        with self.assertRaisesRegex(ValueError,'Duplicate circuit word'):read_program(self.prog,_digest(self.prog),MOD)
    def test_program_circuit_limit(self):
        self.prog['circuits']*=65
        with self.assertRaises(ValueError):read_program(self.prog,_digest(self.prog),MOD)
    def test_program_target(self):
        with self.assertRaisesRegex(ValueError,'Program target mismatch'):read_program(self.prog,_digest(self.prog),BASE)
    def test_word_out_of_target(self):
        self.prog['circuits'][0]['word']='alheia'
        with self.assertRaisesRegex(ValueError,'Program target mismatch'):read_program(self.prog,_digest(self.prog),MOD)
    def test_complete_reproduction(self):
        re,diag=self.do_replay();self.assertEqual(re,self.ref);self.assertTrue(diag['reconciliation_passed'])
        self.assertEqual(diag['replayed_reference_sha256'],_digest(re));self.assertEqual(diag['checks'][0]['reproduced_inputs'],4)
    def test_empty_declaration(self):
        self.ref['observations']=[];re,diag=self.do_replay();self.assertEqual(re,reference());self.assertEqual(len(diag['checks'][0]['missing_declared_inputs']),4)
    def test_partial_declaration(self):
        self.ref['observations']=self.ref['observations'][1:3];re,diag=self.do_replay();self.assertEqual(re,reference());self.assertEqual(diag['checks'][0]['declared_distinct_inputs'],2)
    def test_repeated_declaration(self):
        self.ref['observations']=self.ref['observations'][:1]*4;_,diag=self.do_replay()
        self.assertEqual(diag['checks'][0]['declared_count'],4);self.assertEqual(diag['checks'][0]['declared_distinct_inputs'],1)
    def test_divergent_declaration(self):
        self.ref['observations'][0]['observed']=1;_,diag=self.do_replay()
        self.assertFalse(diag['reconciliation_passed']);self.assertEqual(diag['checks'][0]['divergences'],[{'a':0,'b':0,'declared':1,'reproduced':0}])
    def test_missing_circuit(self):
        self.prog['circuits']=[];_,diag=self.do_replay()
        self.assertEqual(diag['missing_circuits'],['suavemente']);self.assertFalse(diag['reconciliation_passed'])
    def test_run_complete(self):
        o=self.run_proposal();self.assertEqual(o['status'],'proposed');self.assertTrue(o['replay']['verified_reproduced_functions']);self.assertFalse(o['replay']['program_grounding_verified'])
        self.assertFalse({'state','trace','initial','terminal'}&o.keys())
    def test_reconcile_empty(self):
        self.ref['observations']=[];o=self.run_proposal();self.assertEqual(o['status'],'proposed')
        self.assertFalse(self.run_proposal('verify_declared')['signatures'])
    def test_reconcile_divergence(self):
        self.ref['observations'][0]['observed']=1;o=self.run_proposal()
        self.assertEqual(o['reason'],'replay_rejected');self.assertFalse(o['formal_challenge']['verified_challenged_functions'])
        self.assertTrue(self.run_proposal('replay_only')['signatures'])
    def test_refuted_no_repair(self):
        self.ref=reference(observations=rows('other'));self.prog=program(circuits=[circ(gates=[gate('g','and','a','b')],output='g')])
        o=self.run_proposal();self.assertFalse(o['signatures']);self.assertEqual(o['formal_challenge']['checks'][0]['status'],'refuted')
    def test_upstream_provenance(self):
        self.reg['sources'][0]['trust']='revoked';o=self.run_proposal();self.assertFalse(o['signatures']);self.assertEqual(o['reason'],'provenance_rejected')
    def test_prior_not_reproduced(self):
        self.ref=reference(BASE,observations=[]);self.prog=program(BASE,[])
        o=self.run_proposal(text=BASE,packet=EMPTY);self.assertTrue(o['signatures']);self.assertEqual(o['replay']['status'],'prior_proposal_not_reproduced')
    def test_missing_both_required(self):
        self.ref['observations']=[];self.prog['circuits']=[];o=self.run_proposal();self.assertEqual(o['replay']['missing_circuits'],['suavemente']);self.assertFalse(o['signatures'])
    def test_no_grounding_inference(self):
        o=self.run_proposal();self.assertTrue(o['replay']['verified_reproduced_functions']);self.assertFalse(o['replay']['program_grounding_verified'])
    def test_no_mutation(self):
        p,r=deepcopy(self.prog),deepcopy(self.ref);self.run_proposal();self.assertEqual((p,r),(self.prog,self.ref))
    def test_no_bypass(self):
        with self.assertRaises(ValueError):self.run_proposal('bypass')

if __name__=='__main__':unittest.main()
