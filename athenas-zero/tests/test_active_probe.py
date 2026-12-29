"""E-034 advisory planning: optimal residual, budget, pin and epistemic limits."""
import unittest
from copy import deepcopy
from itertools import product
from athenas_zero.active_probe import plan,read_contract,read_transcript,Planner
from athenas_zero.portuguese import _digest

def ct(patterns=((0,0),(0,1),(1,0),(1,1)),costs=(1,1),available=(True,True),budget=2):
    p=[{'id':chr(97+i),'cost':c,'available':v} for i,(c,v) in enumerate(zip(costs,available))]
    return {'schema':1,'kind':'finite_binary_probe','budget':budget,'probes':p,
            'hypotheses':[{'id':f'h{i:02d}','predictions':{x['id']:bit for x,bit in zip(p,pattern)}} for i,pattern in enumerate(patterns)]}
def tr(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}
def run(c,obs=(),mode='optimal'):
    t=tr(c,obs);return plan(c,_digest(c),t,_digest(t),mode)

class ActiveProbeTests(unittest.TestCase):
    def setUp(self):self.c=ct();self.t=tr(self.c)
    def test_initial_request(self):
        o=run(self.c);self.assertEqual(o['status'],'request_observation');self.assertEqual(o['recommendation']['probe'],'a')
        self.assertEqual(o['recommendation']['if_0'],['h00','h01']);self.assertEqual(o['recommendation']['if_1'],['h02','h03'])
    def test_minimax_bound(self):
        o=run(self.c);self.assertEqual(o['optimal_worst_residual'],1);self.assertEqual(o['minimum_guaranteed_identification_cost'],2)
    def test_after_observation(self):
        o=run(self.c,[('a',1)]);self.assertEqual(o['survivors'],['h02','h03']);self.assertEqual(o['remaining_budget'],1);self.assertEqual(o['recommendation']['probe'],'b')
    def test_identified(self):
        o=run(self.c,[('a',1),('b',0)]);self.assertEqual(o['status'],'identified_relative_to_contract');self.assertEqual(o['survivors'],['h02'])
        self.assertIsNone(o['recommendation']);self.assertFalse(o['hypothesis_truth_verified'])
    def test_no_acquisition(self):
        self.assertFalse(run(self.c)['observations_acquired'])
    def test_budget_zero(self):
        o=run(ct(budget=0));self.assertEqual(o['status'],'budget_limited');self.assertEqual(o['optimal_worst_residual'],4);self.assertFalse(o['guaranteed_identification_within_budget'])
    def test_budget_one(self):
        o=run(ct(budget=1));self.assertEqual(o['optimal_worst_residual'],2);self.assertEqual(o['minimum_guaranteed_identification_cost'],2)
    def test_unavailable_discriminant(self):
        o=run(ct(available=(False,True)),[('b',0)]);self.assertEqual(o['status'],'indistinguishable');self.assertEqual(o['inaccessible_discriminants'],['a'])
    def test_equivalent(self):
        o=run(ct(patterns=((0,0),(0,0))));self.assertEqual(o['status'],'indistinguishable');self.assertIsNone(o['minimum_guaranteed_identification_cost']);self.assertEqual(o['accessible_equivalence_classes'],[['h00','h01']])
    def test_one_hypothesis(self):
        o=run(ct(patterns=((0,1),)));self.assertEqual(o['status'],'identified_relative_to_contract');self.assertEqual(o['minimum_guaranteed_identification_cost'],0)
    def test_inconsistent(self):
        o=run(ct(patterns=((0,0),(1,1))),[('a',0),('b',1)]);self.assertEqual(o['status'],'inconsistent_observations');self.assertEqual(o['survivors'],[])
        self.assertEqual(o['optimal_worst_residual'],0);self.assertFalse(o['guaranteed_identification_within_budget'])
    def test_unavailable_never_requested(self):
        o=run(ct(available=(False,True)));self.assertEqual(o['recommendation']['probe'],'b');self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_cost_tie(self):
        o=run(ct(patterns=((0,0),(1,1)),costs=(2,1),budget=2));self.assertEqual(o['recommendation']['probe'],'b')
    def test_guarantee_weighted(self):
        o=run(ct(costs=(5,3),budget=7));self.assertEqual(o['minimum_guaranteed_identification_cost'],8);self.assertEqual(o['optimal_worst_residual'],2)
    def test_guarantee_over_budget(self):
        o=run(ct(costs=(64,64),budget=64));self.assertEqual(o['minimum_guaranteed_identification_cost'],128);self.assertEqual(o['optimal_worst_residual'],2)
    def test_all_sixteen(self):
        c=ct(tuple(product((0,1),repeat=4)),(1,1,1,1),(True,)*4,4);o=run(c);self.assertEqual(o['optimal_worst_residual'],1);self.assertEqual(o['minimum_guaranteed_identification_cost'],4)
    def test_all_sixteen_three_queries(self):
        c=ct(tuple(product((0,1),repeat=4)),(1,1,1,1),(True,)*4,3);self.assertEqual(run(c)['optimal_worst_residual'],2)
    def test_deterministic_order(self):
        c=deepcopy(self.c);c['hypotheses'].reverse();c['probes'].reverse()
        self.assertEqual(run(c)['recommendation'],run(self.c)['recommendation'])
    def test_baseline_fixed(self):
        c=ct(patterns=((0,0),(1,1)),costs=(2,1),budget=2);self.assertEqual(run(c,mode='fixed')['recommendation']['probe'],'a')
    def test_baseline_greedy(self):
        c=ct(patterns=((0,0),(1,1)),costs=(2,1),budget=2);self.assertEqual(run(c,mode='greedy')['recommendation']['probe'],'b')
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):run(self.c,mode='unrestricted')
    def test_contract_pin(self):
        with self.assertRaisesRegex(ValueError,'contract pin mismatch'):plan(self.c,'0'*64,self.t,_digest(self.t))
    def test_contract_pin_syntax(self):
        with self.assertRaises(ValueError):plan(self.c,'bad',self.t,_digest(self.t))
    def test_transcript_pin(self):
        with self.assertRaisesRegex(ValueError,'Transcript pin mismatch'):plan(self.c,_digest(self.c),self.t,'0'*64)
    def test_transcript_binding(self):
        t=deepcopy(self.t);t['contract_sha256']='1'*64
        with self.assertRaisesRegex(ValueError,'Transcript contract mismatch'):plan(self.c,_digest(self.c),t,_digest(t))
    def test_contract_schema(self):
        self.c['schema']=True
        with self.assertRaises(ValueError):run(self.c)
    def test_contract_kind(self):
        self.c['kind']='arbitrary_program'
        with self.assertRaises(ValueError):run(self.c)
    def test_contract_extra_key(self):
        self.c['gold']='h00'
        with self.assertRaises(ValueError):run(self.c)
    def test_budget_bounds(self):
        for b in (-1,65,True):
            with self.assertRaises(ValueError):run(ct(budget=b))
    def test_cost_bounds(self):
        for b in (0,65,True):
            with self.assertRaises(ValueError):run(ct(costs=(b,1)))
    def test_probe_availability_type(self):
        with self.assertRaises(ValueError):run(ct(available=(1,True)))
    def test_no_probes(self):
        self.c['probes']=[]
        with self.assertRaises(ValueError):run(self.c)
    def test_probe_bound(self):
        c=ct(((0,)*9,(1,)*9),(1,)*9,(True,)*9)
        with self.assertRaises(ValueError):run(c)
    def test_hypothesis_bound(self):
        with self.assertRaises(ValueError):run(ct(((0,0),)*17))
    def test_no_hypotheses(self):
        with self.assertRaises(ValueError):run(ct(()))
    def test_duplicate_probe(self):
        self.c['probes'].append(self.c['probes'][0])
        with self.assertRaises(ValueError):run(self.c)
    def test_duplicate_hypothesis(self):
        self.c['hypotheses'].append(self.c['hypotheses'][0])
        with self.assertRaises(ValueError):run(self.c)
    def test_missing_prediction(self):
        del self.c['hypotheses'][0]['predictions']['a']
        with self.assertRaises(ValueError):run(self.c)
    def test_unknown_prediction(self):
        self.c['hypotheses'][0]['predictions']['c']=1
        with self.assertRaises(ValueError):run(self.c)
    def test_nonbinary_prediction(self):
        self.c['hypotheses'][0]['predictions']['a']=True
        with self.assertRaises(ValueError):run(self.c)
    def test_duplicate_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',0)])
    def test_conflicting_duplicate(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',1)])
    def test_unknown_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('z',0)])
    def test_unavailable_observation(self):
        with self.assertRaises(ValueError):run(ct(available=(False,True)),[('a',0)])
    def test_nonbinary_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',True)])
    def test_spend_limit(self):
        with self.assertRaisesRegex(ValueError,'budget exceeded'):run(ct(budget=1),[('a',0),('b',0)])
    def test_transcript_no_label(self):
        self.t['observations']=[{'probe':'a','observed':0,'truth':'h00'}]
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),self.t,_digest(self.t))
    def test_transcript_schema(self):
        self.t['schema']=True
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),self.t,_digest(self.t))
    def test_transcript_no_edit(self):
        a,b=deepcopy(self.c),deepcopy(self.t);plan(self.c,_digest(self.c),self.t,_digest(self.t));self.assertEqual((a,b),(self.c,self.t))
    def test_coherent_false_not_truth(self):
        # Actual h00 is not an API input; a false but consistent 1,1 selects h03.
        o=run(self.c,[('a',1),('b',1)]);self.assertEqual(o['survivors'],['h03']);self.assertFalse(o['hypothesis_truth_verified'])
    def test_optimal_vs_explicit_small_solver(self):
        # Exhaustive 3-hypothesis binary 3-probe matrices, sampled deterministically.
        import random
        rng=random.Random(67)
        for _ in range(80):
            patterns=tuple(tuple(rng.randrange(2) for _ in range(3)) for _ in range(3));costs=tuple(1+rng.randrange(3) for _ in range(3));b=rng.randrange(5)
            def brute(s,tests,b):
                scores=[len(s)]
                for p in tests:
                    if costs[p]>b:continue
                    x=tuple(i for i in s if not patterns[i][p]);y=tuple(i for i in s if patterns[i][p])
                    if x and y:
                        t=tuple(j for j in tests if j!=p);scores.append(max(brute(x,t,b-costs[p]),brute(y,t,b-costs[p])))
                return min(scores)
            self.assertEqual(run(ct(patterns,costs,(True,)*3,b))['optimal_worst_residual'],brute((0,1,2),(0,1,2),b))

if __name__=='__main__':unittest.main()
