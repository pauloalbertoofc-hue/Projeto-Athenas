"""E-035 finite bounded-error inference and robust planning."""
import unittest
from copy import deepcopy
from itertools import combinations,product
from athenas_zero.noisy_probe import plan,read_contract,ball_volume,ideal_contract,RobustPlanner
from athenas_zero.active_probe import plan as ideal_plan
from athenas_zero.portuguese import _digest

def ct(patterns=((0,0,0),(1,1,1)),costs=(1,1,1),available=(True,True,True),budget=3,e=1):
    p=[{'id':chr(97+i),'cost':c,'available':a} for i,(c,a) in enumerate(zip(costs,available))]
    return {'schema':1,'kind':'finite_noisy_binary_probe','budget':budget,'max_errors':e,'probes':p,'hypotheses':[{'id':f'h{i:02d}','predictions':{x['id']:v for x,v in zip(p,row)}} for i,row in enumerate(patterns)]}
def tr(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}
def run(c,obs=(),mode='optimal'):
    t=tr(c,obs);return plan(c,_digest(c),t,_digest(t),mode)

class NoisyProbeTests(unittest.TestCase):
    def setUp(self):self.c=ct();self.t=tr(self.c)
    def test_initial_request(self):
        o=run(self.c);self.assertEqual(o['status'],'request_observation');self.assertEqual(o['recommendation']['probe'],'a')
        self.assertEqual(o['recommendation']['branches']['0']['survivors'],['h00','h01']);self.assertEqual(o['recommendation']['branches']['1']['survivors'],['h00','h01'])
    def test_one_wrong_not_eliminated(self):
        o=run(self.c,[('a',1)]);self.assertEqual(o['survivors'],['h00','h01']);self.assertEqual(o['remaining_error_allowances'],{'h00':0,'h01':1})
    def test_two_wrong_eliminate(self):
        o=run(self.c,[('a',1),('b',1)]);self.assertEqual(o['status'],'identified_under_error_bound');self.assertEqual(o['survivors'],['h01'])
        self.assertEqual(o['discrepancies_by_hypothesis'],{'h00':2,'h01':0})
    def test_correct_after_one_wrong(self):
        o=run(self.c,[('a',1),('b',0),('c',0)]);self.assertEqual(o['survivors'],['h00']);self.assertEqual(o['status'],'identified_under_error_bound')
    def test_guarantee_distance_three(self):
        o=run(self.c);self.assertEqual(o['minimum_guaranteed_identification_cost'],3);self.assertEqual(o['optimal_worst_residual'],1);self.assertEqual(o['overlapping_response_pairs'],[])
    def test_budget_two(self):
        o=run(ct(budget=2));self.assertEqual(o['optimal_worst_residual'],2);self.assertFalse(o['guaranteed_identification_within_budget'])
    def test_weighted_cost(self):
        o=run(ct(costs=(2,3,4),budget=8));self.assertEqual(o['minimum_guaranteed_identification_cost'],9)
    def test_pair_overlap_distance_two(self):
        c=ct(((0,0),(1,1)),(1,1),(True,True),2,1);o=run(c)
        self.assertIsNone(o['minimum_guaranteed_identification_cost']);self.assertEqual(o['overlapping_response_pairs'],[{'hypotheses':['h00','h01'],'distance':2,'combined_remaining_allowance':2}]);self.assertIsNotNone(o['recommendation'])
    def test_overlap_some_identification_possible(self):
        c=ct(((0,0),(1,1)),(1,1),(True,True),2,1)
        self.assertEqual(run(c,[('a',0),('b',0)])['survivors'],['h00'])
        self.assertEqual(run(c,[('a',0),('b',1)])['status'],'indistinguishable_under_error_bound')
    def test_blocked_distance(self):
        o=run(ct(available=(True,True,False)));self.assertIsNone(o['minimum_guaranteed_identification_cost']);self.assertEqual(o['overlapping_response_pairs'][0]['distance'],2)
    def test_identical_balls(self):
        c=ct(((0,),(1,)),(1,),(True,),1,1);o=run(c)
        self.assertEqual(o['status'],'indistinguishable_under_error_bound');self.assertIsNone(o['recommendation'])
    def test_equal_predictions_different_allowances(self):
        c=ct(((0,0,0),(1,0,0)));o=run(c,[('a',0)])
        self.assertEqual(o['status'],'request_observation');self.assertEqual(run(c,[('a',0),('b',1)])['survivors'],['h00'])
    def test_e2_distance_five(self):
        c=ct(((0,)*5,(1,)*5),(1,)*5,(True,)*5,5,2);o=run(c)
        self.assertEqual(o['minimum_guaranteed_identification_cost'],5);self.assertEqual(run(c,zip('abcde',(0,1,0,1,0)))['survivors'],['h00'])
    def test_inconsistent(self):
        c=ct(((0,)*4,(1,)*4),(1,)*4,(True,)*4,4,1);o=run(c,zip('abcd',(0,0,1,1)))
        self.assertEqual(o['status'],'inconsistent_under_error_bound');self.assertEqual(o['survivors'],[]);self.assertIsNone(o['minimum_guaranteed_identification_cost']);self.assertEqual(o['optimal_worst_residual'],0)
    def test_budget_limited(self):
        o=run(ct(budget=0));self.assertEqual(o['status'],'budget_limited')
    def test_flags_never_truth(self):
        o=run(self.c,[('a',0),('b',0)])
        for k in ('error_bound_verified','observations_acquired','hypothesis_truth_verified'):self.assertFalse(o[k])
    def test_beyond_bound_false(self):
        # Latent h00, two flipped responses agree with h01; no truth claim.
        o=run(self.c,[('a',1),('b',1)]);self.assertEqual(o['survivors'],['h01']);self.assertFalse(o['error_bound_verified'])
    def test_e0_values(self):
        import random
        rng=random.Random(1027)
        for _ in range(40):
            patterns=tuple(tuple(rng.randrange(2) for j in range(4)) for i in range(5));costs=tuple(1+rng.randrange(3) for _ in range(4));avail=tuple(bool(rng.randrange(2)) for _ in range(4));b=rng.randrange(9)
            c=ct(patterns,costs,avail,b,0);old=ideal_contract(c);t=tr(old);a=ideal_plan(old,_digest(old),t,_digest(t));n=run(c)
            for k in ('optimal_worst_residual','minimum_guaranteed_identification_cost'):self.assertEqual(a[k],n[k])
    def test_one_answer_probe_skipped(self):
        c=ct(((0,0),(0,1)),(1,2),(True,True),2,0);o=run(c)
        self.assertEqual(o['recommendation']['probe'],'b');self.assertEqual(o['two_answer_probes'],['b'])
    def test_exhaustive_one_error(self):
        for mode in ('fixed','greedy','optimal'):
            for h in self.c['hypotheses']:
                for f in [(),*combinations('abc',1)]:
                    hist=[]
                    for _ in range(4):
                        o=run(self.c,hist,mode);self.assertIn(h['id'],o['survivors'])
                        if not o['recommendation']:break
                        p=o['recommendation']['probe'];hist.append((p,h['predictions'][p]^int(p in f)))
                    self.assertEqual(o['survivors'],[h['id']])
    def test_ball_volume(self):
        self.assertEqual([ball_volume(3,r) for r in range(-1,5)],[0,1,4,7,8,8])
    def test_no_gain_no_guarantee_still_queries(self):
        o=run(ct(budget=1));self.assertEqual(o['optimal_worst_residual'],2);self.assertEqual(o['status'],'request_observation')
    def test_all_unavailable(self):
        o=run(ct(available=(False,False,False)));self.assertEqual(o['status'],'indistinguishable_under_error_bound');self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_one_hypothesis(self):
        o=run(ct(patterns=((0,0,0),)));self.assertEqual(o['status'],'identified_under_error_bound');self.assertEqual(o['minimum_guaranteed_identification_cost'],0)
    def test_order_independence(self):
        a=run(self.c,[('a',1),('b',0)]);b=run(self.c,[('b',0),('a',1)])
        for k in ('survivors','remaining_error_allowances','optimal_worst_residual','recommendation'):self.assertEqual(a[k],b[k])
    def test_nonmutating(self):
        c,t=deepcopy(self.c),deepcopy(self.t)
        plan(self.c,_digest(self.c),self.t,_digest(self.t));self.assertEqual((c,t),(self.c,self.t))
    def test_bad_error_bound(self):
        for e in (-1,3,True,1.5):
            with self.assertRaises(ValueError):run(ct(e=e))
    def test_contract_kind(self):
        self.c['kind']='finite_binary_probe'
        with self.assertRaises(ValueError):run(self.c)
    def test_contract_schema_type(self):
        self.c['schema']=True
        with self.assertRaises(ValueError):run(self.c)
    def test_contract_extra_field(self):
        self.c['truth']='h00'
        with self.assertRaises(ValueError):run(self.c)
    def test_bad_pin(self):
        with self.assertRaisesRegex(ValueError,'Noisy contract pin mismatch'):plan(self.c,'0'*64,self.t,_digest(self.t))
    def test_bad_pin_syntax(self):
        with self.assertRaises(ValueError):plan(self.c,'bad',self.t,_digest(self.t))
    def test_transcript_pin(self):
        with self.assertRaisesRegex(ValueError,'Transcript pin mismatch'):plan(self.c,_digest(self.c),self.t,'0'*64)
    def test_wrong_binding(self):
        self.t['contract_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'Transcript contract mismatch'):plan(self.c,_digest(self.c),self.t,_digest(self.t))
    def test_duplicate_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',1)])
    def test_duplicate_even_same(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',0)])
    def test_unavailable_observation(self):
        with self.assertRaises(ValueError):run(ct(available=(True,False,True)),[('b',0)])
    def test_unknown_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('z',0)])
    def test_boolean_observation_invalid(self):
        with self.assertRaises(ValueError):run(self.c,[('a',True)])
    def test_budget_exceeded(self):
        with self.assertRaisesRegex(ValueError,'budget exceeded'):run(ct(budget=1),[('a',0),('b',1)])
    def test_prediction_missing(self):
        del self.c['hypotheses'][0]['predictions']['a']
        with self.assertRaises(ValueError):run(self.c)
    def test_prediction_boolean_invalid(self):
        self.c['hypotheses'][0]['predictions']['a']=False
        with self.assertRaises(ValueError):run(self.c)
    def test_unsupported_mode(self):
        with self.assertRaises(ValueError):run(self.c,mode='bypass')
    def test_probe_limit(self):
        with self.assertRaises(ValueError):run(ct(((0,)*9,(1,)*9),(1,)*9,(True,)*9))
    def test_hypothesis_limit(self):
        with self.assertRaises(ValueError):run(ct(((0,0,0),)*17))
    def test_impossible_branch(self):
        c=ct(((0,0),(1,0)),(1,1),(True,True),2,0);o=run(c)
        self.assertEqual(o['recommendation']['probe'],'a')
        self.assertTrue(o['recommendation']['branches']['0']['possible_under_bound'])
        self.assertTrue(o['recommendation']['branches']['1']['possible_under_bound'])
    def test_hamming_overlap_diagnostic_all_radii_small(self):
        # Check pair criterion by independently enumerating response strings.
        from itertools import product
        for n in range(1,5):
            pts=list(product((0,1),repeat=n))
            for a,b in zip(pts,reversed(pts)):
                for e in range(3):
                    c=ct((a,b),(1,)*n,(True,)*n,n,e);o=run(c)
                    common=any(sum(x!=y for x,y in zip(a,z))<=e and sum(x!=y for x,y in zip(b,z))<=e for z in pts)
                    self.assertEqual(bool(o['overlapping_response_pairs']),common)
                    self.assertEqual(o['minimum_guaranteed_identification_cost'] is None,common)

if __name__=='__main__':unittest.main()
