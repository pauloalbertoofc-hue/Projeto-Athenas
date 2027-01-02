"""E-040 exact finite induction, held-out observation discipline, pinned proposals."""
import unittest
import json
import os
import subprocess
import sys
import tempfile
from copy import deepcopy
from itertools import product
from pathlib import Path
from athenas_zero.induction import propose,validate,read_contract,candidate_id
from athenas_zero.portuguese import _digest


def ct(degree=1,terms=1):
    return {'schema':1,'kind':'finite_sparse_correction','features':['x','y'],'max_degree':degree,'max_terms':terms,
        'points':[{'id':p,'values':dict(zip(('x','y'),v)),'role':role} for p,v,role in
                  zip('abcd',product((0,1),repeat=2),('discovery','validation','reserved','reserved'))],
        'bases':[{'id':'b0','predictions':dict.fromkeys('abcd',0)}]}


def disc(c,obs=(('a',0),)):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'point':p,'observed':y} for p,y in obs]}


def gen(c,obs=(('a',0),),mode='structured'):
    d=disc(c,obs);return propose(c,_digest(c),d,_digest(d),mode)


def check(c,r,obs=(('b',1),),discovery=(('a',0),)):
    d=disc(c,discovery);p=r['proposal'];pin=r['proposal_sha256']
    v={'schema':1,'contract_sha256':_digest(c),'proposal_sha256':pin,'observations':[{'point':p,'observed':y} for p,y in obs]}
    return validate(c,_digest(c),d,_digest(d),p,pin,v,_digest(v))


class InductionTests(unittest.TestCase):
    def setUp(self):self.c=ct()
    def test_proposal_complete(self):
        r=gen(self.c)
        self.assertEqual(r['candidate_count'],3)
        self.assertEqual(r['novel_candidate_count'],2)
        self.assertEqual({tuple(c['predictions'].values()) for c in r['proposal']['candidates']},{(0,0,0,0),(0,0,1,1),(0,1,0,1)})
    def test_discovery_discrepancy(self):
        r=gen(self.c,[('a',1)])
        self.assertEqual(r['base_discrepancies'],{'b0':1})
        c=r['proposal']['candidates'][0]
        self.assertEqual(c['predictions'],dict.fromkeys('abcd',1))
        self.assertEqual(c['representations'],[{'base':'b0','terms':[[]]}])
    def test_validation_correct_unique(self):
        r=gen(self.c);q=check(self.c,r)
        self.assertEqual(q['status'],'unique_supported_under_family')
        self.assertTrue(q['novel_unique_supported_conditionally'])
        self.assertEqual(q['reserved_consensus_predictions'],{'c':0,'d':1})
        self.assertEqual(q['survivor_ids'],[candidate_id({'a':0,'b':1,'c':0,'d':1})])
    def test_ambiguous_validation(self):
        q=check(self.c,gen(self.c),[('b',0)])
        self.assertEqual(q['status'],'ambiguous_after_validation')
        self.assertEqual(q['survivor_count'],2)
        self.assertEqual(q['reserved_consensus_predictions'],{'c':None,'d':None})
    def test_unique_but_validation_pending(self):
        c=ct(terms=0);q=check(c,gen(c),[])
        self.assertEqual(q['status'],'validation_pending')
        self.assertEqual(q['survivor_count'],1)
        self.assertFalse(q['unique_supported_conditionally'])
    def test_all_refuted(self):
        c=ct(terms=0);q=check(c,gen(c))
        self.assertEqual(q['status'],'all_candidates_refuted')
        self.assertEqual(q['reserved_consensus_predictions'],{'c':None,'d':None})
    def test_no_candidates(self):
        c=ct(terms=0);r=gen(c,[('a',1)])
        self.assertEqual(r['status'],'no_candidate_after_discovery')
        self.assertEqual(check(c,r,discovery=[('a',1)])['status'],'no_candidate_after_discovery')
    def test_minimum_bias(self):
        r=gen(self.c,mode='minimum')
        self.assertEqual(r['candidate_count'],1)
        self.assertEqual(check(self.c,r)['status'],'all_candidates_refuted')
    def test_memorization_only_discovery(self):
        r=gen(self.c,[('a',1)],'memorization')
        p=r['proposal']['candidates'][0]
        self.assertEqual(p['predictions'],{'a':1,'b':0,'c':0,'d':0})
        self.assertEqual(p['representations'],[{'base':'b0','patched_discovery_points':['a']}])
    def test_quadratic_term(self):
        c=ct(degree=2)
        r=gen(c)
        self.assertIn({'a':0,'b':0,'c':0,'d':1},[x['predictions'] for x in r['proposal']['candidates']])
    def test_no_quadratic_linear(self):
        self.assertNotIn({'a':0,'b':0,'c':0,'d':1},[x['predictions'] for x in gen(self.c)['proposal']['candidates']])
    def test_two_terms_xor(self):
        c=ct(terms=2)
        self.assertIn({'a':0,'b':1,'c':1,'d':0},[x['predictions'] for x in gen(c)['proposal']['candidates']])
    def test_dedup_equivalent_bases(self):
        self.c['bases'].append({'id':'b1','predictions':dict.fromkeys('abcd',0)})
        r=gen(self.c)
        self.assertEqual(r['candidate_count'],3)
        self.assertTrue(all(len(c['representations'])==2 for c in r['proposal']['candidates']))
    def test_known_base_ids(self):
        r=gen(self.c)
        base=next(c for c in r['proposal']['candidates'] if c['known_base_ids'])
        self.assertEqual(base['known_base_ids'],['b0'])
    def test_proposal_deterministic(self):
        self.assertEqual(gen(self.c),gen(self.c))
    def test_prediction_id_hash(self):
        for c in gen(self.c)['proposal']['candidates']:
            self.assertEqual(c['id'],candidate_id(c['predictions']))
    def test_role_ids_committed(self):
        p=gen(self.c)['proposal']
        self.assertEqual(p['validation_point_ids'],['b'])
        self.assertEqual(p['reserved_point_ids'],['c','d'])
    def test_no_promotion_or_truth(self):
        r=gen(self.c);q=check(self.c,r)
        for k in ('validation_outcomes_used','reserved_outcomes_used','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(r[k],False)
        for k in ('reserved_outcomes_used','observations_acquired','validation_independence_verified','family_complete_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(q[k],False)
    def test_validation_does_not_mutate_proposal(self):
        r=gen(self.c);before=deepcopy(r)
        check(self.c,r)
        self.assertEqual(r,before)
    def test_recomputed_pin_does_not_authorize_cherry_picking(self):
        r=gen(self.c)
        r['proposal']['candidates'].pop()
        r['proposal_sha256']=_digest(r['proposal'])
        with self.assertRaises(ValueError):check(self.c,r)
    def test_recomputed_pin_does_not_authorize_pred_change(self):
        r=gen(self.c);r['proposal']['candidates'][0]['predictions']['c']^=1
        r['proposal_sha256']=_digest(r['proposal'])
        with self.assertRaises(ValueError):check(self.c,r)
    def test_changed_validation_partition_rejected(self):
        r=gen(self.c);r['proposal']['validation_point_ids'].append('c');r['proposal_sha256']=_digest(r['proposal'])
        with self.assertRaises(ValueError):check(self.c,r)
    def test_wrong_proposal_pin(self):
        r=gen(self.c);r['proposal_sha256']='0'*64
        with self.assertRaises(ValueError):check(self.c,r)
    def test_discovery_link_changed(self):
        r=gen(self.c)
        with self.assertRaises(ValueError):check(self.c,r,discovery=[('a',1)])
    def test_validation_reuses_discovery(self):
        with self.assertRaises(ValueError):check(self.c,gen(self.c),[('a',0)])
    def test_validation_uses_reserved(self):
        with self.assertRaises(ValueError):check(self.c,gen(self.c),[('c',0)])
    def test_discovery_uses_validation(self):
        with self.assertRaises(ValueError):gen(self.c,[('b',0)])
    def test_discovery_uses_reserved(self):
        with self.assertRaises(ValueError):gen(self.c,[('c',0)])
    def test_incomplete_discovery(self):
        with self.assertRaises(ValueError):gen(self.c,[])
    def test_repeat_discovery(self):
        with self.assertRaises(ValueError):gen(self.c,[('a',0),('a',0)])
    def test_repeat_validation(self):
        with self.assertRaises(ValueError):check(self.c,gen(self.c),[('b',0),('b',1)])
    def test_bool_observed(self):
        with self.assertRaises(ValueError):gen(self.c,[('a',True)])
    def test_wrong_validation_binding(self):
        c=self.c;r=gen(c);d=disc(c);v={'schema':1,'contract_sha256':_digest(c),'proposal_sha256':'0'*64,'observations':[]}
        with self.assertRaises(ValueError):validate(c,_digest(c),d,_digest(d),r['proposal'],r['proposal_sha256'],v,_digest(v))
    def test_wrong_discovery_pin(self):
        with self.assertRaises(ValueError):propose(self.c,_digest(self.c),disc(self.c),'0'*64)
    def test_wrong_validation_pin(self):
        c=self.c;r=gen(c);d=disc(c);v={'schema':1,'contract_sha256':_digest(c),'proposal_sha256':r['proposal_sha256'],'observations':[]}
        with self.assertRaises(ValueError):validate(c,_digest(c),d,_digest(d),r['proposal'],r['proposal_sha256'],v,'0'*64)
    def test_wrong_contract_pin(self):
        with self.assertRaises(ValueError):read_contract(self.c,'0'*64)
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):gen(self.c,mode='bad')
    def bad(self,mutate):
        c=deepcopy(self.c);mutate(c)
        with self.assertRaises(ValueError):gen(c)
    def test_wrong_kind(self):self.bad(lambda c:c.update(kind='other'))
    def test_duplicate_features(self):self.bad(lambda c:c.update(features=['x','x']))
    def test_invalid_degree(self):self.bad(lambda c:c.update(max_degree=3))
    def test_bool_terms(self):self.bad(lambda c:c.update(max_terms=True))
    def test_excess_terms(self):self.bad(lambda c:c.update(max_terms=3))
    def test_missing_point(self):self.bad(lambda c:c['points'].pop())
    def test_duplicate_point_id(self):self.bad(lambda c:c['points'][1].update(id='a'))
    def test_duplicate_vector(self):self.bad(lambda c:c['points'][1].update(values={'x':0,'y':0}))
    def test_missing_reserved(self):self.bad(lambda c:[p.update(role='validation') for p in c['points'] if p['role']=='reserved'])
    def test_bad_role(self):self.bad(lambda c:c['points'][0].update(role='train'))
    def test_bool_feature(self):self.bad(lambda c:c['points'][0]['values'].update(x=False))
    def test_missing_base_value(self):self.bad(lambda c:c['bases'][0]['predictions'].pop('a'))
    def test_duplicate_base(self):self.bad(lambda c:c['bases'].append(deepcopy(c['bases'][0])))
    def test_bool_prediction(self):self.bad(lambda c:c['bases'][0]['predictions'].update(a=True))


class InductionCLI(unittest.TestCase):
    def invoke(self,c,command='propose-correction',val=(('b',1),),mutate=None):
        root=Path(__file__).resolve().parents[1]
        d=disc(c);r=gen(c);p=r['proposal']
        v={'schema':1,'contract_sha256':_digest(c),'proposal_sha256':r['proposal_sha256'],'observations':[{'point':k,'observed':y} for k,y in val]}
        objects={'contract':c,'discovery':d,'proposal':p,'validation':v}
        pins={k:_digest(o) for k,o in objects.items()}
        if mutate:mutate(objects,pins)
        with tempfile.TemporaryDirectory() as tmp:
            args=[sys.executable,'-m','athenas_zero',command]
            for k in ('contract','discovery') if command=='propose-correction' else ('contract','discovery','proposal','validation'):
                path=Path(tmp)/(k+'.json');path.write_text(json.dumps(objects[k]))
                args+=['--'+k,str(path),'--'+k+'-sha256',pins[k]]
            return subprocess.run(args,env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)
    def test_cli_propose(self):
        r=self.invoke(ct());self.assertEqual(r.returncode,0);o=json.loads(r.stdout)
        self.assertEqual(o['version'],'0.2.36');self.assertEqual(o['proposal'],gen(ct())['proposal'])
    def test_cli_validate_unique(self):
        r=self.invoke(ct(),'validate-correction');self.assertEqual(r.returncode,0)
        self.assertEqual(json.loads(r.stdout)['status'],'unique_supported_under_family')
    def test_cli_validate_ambiguous(self):
        r=self.invoke(ct(),'validate-correction',[('b',0)]);self.assertEqual(r.returncode,4)
        self.assertEqual(json.loads(r.stdout)['status'],'ambiguous_after_validation')
    def test_cli_validate_pending(self):
        r=self.invoke(ct(),'validate-correction',[]);self.assertEqual(r.returncode,4)
        self.assertEqual(json.loads(r.stdout)['status'],'validation_pending')
    def test_cli_validate_refuted(self):
        r=self.invoke(ct(terms=0),'validate-correction');self.assertEqual(r.returncode,4)
        self.assertEqual(json.loads(r.stdout)['status'],'all_candidates_refuted')
    def test_cli_invalid_discovery_pin(self):
        r=self.invoke(ct(),mutate=lambda o,p:p.update(discovery='0'*64))
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_invalid_proposal_pin(self):
        r=self.invoke(ct(),'validate-correction',mutate=lambda o,p:p.update(proposal='0'*64))
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_reserved_unauthorized(self):
        r=self.invoke(ct(),'validate-correction',[('c',0)])
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

if __name__=='__main__':
    unittest.main()
