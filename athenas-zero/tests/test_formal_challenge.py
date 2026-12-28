"""Finite-domain proof relative to observations, not independent factual verification."""
import unittest
from copy import deepcopy
from athenas_zero.formal_challenge import DOMAIN,response,challenge,read_reference,propose,target_sha
from athenas_zero.portuguese import _digest
from athenas_zero.provenance import EMPTY
from test_contextual_function import fixture,G,C,MOD,BASE
from test_provenance import setup_case

def rows(kind):
    return [(a,b,response(kind,a,b)) for a,b in DOMAIN]
def reference(text=MOD,word='suavemente',observations=None):
    if observations is None:observations=rows('neutral')
    return {'schema':1,'kind':'boolean_modifier_probe','target_sha256':target_sha(text),'observations':[{'word':word,'a':a,'b':b,'observed':y} for a,b,y in observations]}

class FormalChallengeTests(unittest.TestCase):
    def setUp(self):
        self.p,self.r=setup_case();self.ref=reference();self.model=fixture()
    def run_proposal(self,text=MOD,mode='exhaustive',packet=None):
        return propose(self.model,G,C,text,self.p if packet is None else packet,self.r,_digest(self.r),self.ref,_digest(self.ref),mode)
    def test_tables(self):
        self.assertEqual([response('neutral',a,b) for a,b in DOMAIN],[0,0,1,1])
        self.assertEqual([response('possible',a,b) for a,b in DOMAIN],[0,1,1,1])
        self.assertEqual([response('negate',a,b) for a,b in DOMAIN],[1,1,0,0])
        self.assertEqual([response('other',a,b) for a,b in DOMAIN],[0,0,0,1])
    def test_all_functions(self):
        for k in ('neutral','possible','negate','other'):
            q=challenge('nova',k,rows(k));self.assertTrue(q['allowed']);self.assertEqual(q['status'],'verified_finite_function')
    def test_pairwise_counterexamples(self):
        for k in ('neutral','possible','negate','other'):
            for j in ('neutral','possible','negate','other'):
                if k==j:continue
                q=challenge('nova',k,rows(j));self.assertFalse(q['allowed']);self.assertEqual(q['status'],'refuted');self.assertTrue(q['counterexamples'])
    def test_boolean_not_int(self):
        with self.assertRaises(ValueError):response('neutral',True,0)
    def test_unknown_class(self):
        with self.assertRaises(ValueError):response('invented',0,1)
    def test_negative_input(self):
        with self.assertRaises(ValueError):response('neutral',-1,0)
    def test_missing(self):
        self.assertEqual(challenge('nova','neutral',[])['status'],'no_observations')
        self.assertFalse(challenge('nova','neutral',[])['allowed'])
    def test_no_refutation_ablation(self):
        self.assertTrue(challenge('nova','neutral',[],'no_refutation')['allowed'])
    def test_ambiguous(self):
        q=challenge('nova','neutral',[(0,0,0)])
        self.assertEqual(q['status'],'underdetermined');self.assertEqual(q['compatible_classes'],['neutral','possible','other'])
    def test_partial_unique(self):
        obs=[(0,1,0),(1,0,1)]
        q=challenge('nova','neutral',obs)
        self.assertEqual(q['compatible_classes'],['neutral']);self.assertFalse(q['allowed']);self.assertTrue(challenge('nova','neutral',obs,'unique')['allowed'])
    def test_repeated_inputs(self):
        q=challenge('nova','neutral',[(0,0,0)]*4)
        self.assertEqual(q['distinct_inputs'],1);self.assertFalse(q['complete']);self.assertFalse(q['allowed'])
    def test_inconsistent(self):
        q=challenge('nova','neutral',rows('neutral')+[(0,0,1)])
        self.assertEqual(q['status'],'inconsistent_reference');self.assertFalse(q['allowed'])
    def test_outside_family(self):
        q=challenge('nova','neutral',[(0,0,0),(0,1,1),(1,0,1),(1,1,0)])
        self.assertEqual(q['status'],'outside_function_family');self.assertEqual(q['compatible_classes'],[]);self.assertFalse(q['allowed'])
    def test_partial_counterexample(self):
        q=challenge('nova','neutral',[(1,0,0)],'no_refutation')
        self.assertFalse(q['allowed']);self.assertEqual(q['status'],'refuted')
    def test_counterexample_fields(self):
        q=challenge('nova','neutral',[(1,0,0)])
        self.assertEqual(q['counterexamples'],[{'a':1,'b':0,'expected':1,'observed':0}])
    def test_order_independence(self):
        self.assertEqual(challenge('nova','neutral',rows('neutral')),challenge('nova','neutral',list(reversed(rows('neutral')))))
    def test_bad_mode(self):
        with self.assertRaises(ValueError):challenge('nova','neutral',[],'bypass')
    def test_invalid_observation_type(self):
        with self.assertRaises(ValueError):challenge('nova','neutral',[(False,0,0)])
    def test_observation_limit(self):
        with self.assertRaises(ValueError):challenge('nova','neutral',[(0,0,0)]*257)
    def test_read_reference(self):
        self.assertEqual(read_reference(self.ref,_digest(self.ref),MOD)['suavemente'],rows('neutral'))
    def test_pin_bad(self):
        with self.assertRaisesRegex(ValueError,'pin mismatch'):read_reference(self.ref,'0'*64,MOD)
    def test_pin_invalid(self):
        with self.assertRaisesRegex(ValueError,'Invalid reference pin'):read_reference(self.ref,'abc',MOD)
    def test_tampered_observation(self):
        pin=_digest(self.ref);self.ref['observations'][0]['observed']=1
        with self.assertRaisesRegex(ValueError,'pin mismatch'):read_reference(self.ref,pin,MOD)
    def test_wrong_target(self):
        with self.assertRaisesRegex(ValueError,'target mismatch'):read_reference(self.ref,_digest(self.ref),BASE)
    def test_word_not_target(self):
        self.ref['observations'][0]['word']='alheio'
        with self.assertRaisesRegex(ValueError,'target mismatch'):read_reference(self.ref,_digest(self.ref),MOD)
    def test_reference_schema(self):
        self.ref['schema']=True
        with self.assertRaises(ValueError):read_reference(self.ref,_digest(self.ref),MOD)
    def test_reference_kind(self):
        self.ref['kind']='other'
        with self.assertRaises(ValueError):read_reference(self.ref,_digest(self.ref),MOD)
    def test_reference_extra_label(self):
        self.ref['observations'][0]['label']='neutral'
        with self.assertRaises(ValueError):read_reference(self.ref,_digest(self.ref),MOD)
    def test_reference_bool(self):
        self.ref['observations'][0]['observed']=False
        with self.assertRaises(ValueError):read_reference(self.ref,_digest(self.ref),MOD)
    def test_reference_bound(self):
        self.ref['observations']*=65
        with self.assertRaises(ValueError):read_reference(self.ref,_digest(self.ref),MOD)
    def test_full_proposal(self):
        o=self.run_proposal();self.assertEqual(o['status'],'proposed');self.assertTrue(o['formal_challenge']['verified_challenged_functions'])
        for k in ('reference_truth_verified','event_truth_verified','tree_verified'):self.assertFalse(o['formal_challenge'][k])
        self.assertFalse({'state','trace','initial','terminal'}&o.keys())
    def test_missing_reference(self):
        self.ref['observations']=[];o=self.run_proposal()
        self.assertEqual(o['reason'],'formal_challenge_rejected');self.assertFalse(o['signatures'])
    def test_refuted_no_repair(self):
        self.ref=reference(observations=rows('other'));o=self.run_proposal()
        self.assertEqual(o['formal_challenge']['checks'][0]['status'],'refuted');self.assertFalse(o['signatures'])
    def test_provenance_preserved(self):
        self.r['sources'][0]['trust']='revoked';o=self.run_proposal()
        self.assertEqual(o['reason'],'provenance_rejected');self.assertEqual(o['formal_challenge']['status'],'upstream_refusal')
    def test_known_unverified(self):
        self.ref=reference(BASE,observations=[]);o=self.run_proposal(BASE,packet=EMPTY)
        self.assertEqual(o['status'],'proposed');self.assertEqual(o['formal_challenge']['status'],'prior_proposal_not_formally_verified')
        self.assertFalse(o['formal_challenge']['verified_challenged_functions'])
    def test_independence_of_reference_from_proposal(self):
        # A correct digest for a false but coherent table cannot establish truth.
        o=self.run_proposal();self.assertTrue(o['formal_challenge']['verified_challenged_functions']);self.assertFalse(o['formal_challenge']['reference_truth_verified'])
    def test_partial_hidden(self):
        q=challenge('nova','neutral',[(0,1,0),(1,0,1)],'unique');self.assertTrue(q['allowed'])
        q=challenge('nova','neutral',[(0,0,0),(0,1,0),(1,0,1),(1,1,0)])
        self.assertEqual(q['status'],'outside_function_family')
    def test_non_mutating(self):
        p,r,f=deepcopy(self.p),deepcopy(self.r),deepcopy(self.ref);self.run_proposal();self.assertEqual((p,r,f),(self.p,self.r,self.ref))

if __name__=='__main__':unittest.main()
