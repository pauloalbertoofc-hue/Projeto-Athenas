"""E-048 prospective limits, distinction vs guarded acceptance and exact minimum costs."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from athenas_zero.structural_identifiability import assess,_Analysis
from athenas_zero.portuguese import _digest
from athenas_zero.countermodel_planning import _transition,_word_matches
from test_countermodel_planning import fixture,setup,run
from athenas_zero.guarded_discovery import plan


def replay(c,d,dt,answer=0):
    while True:
        r=run(plan,c,d,dt)
        if r['next_observation'] is None:return r['proposal']
        dt['observations'].append({'point':r['next_observation']['point'],'observed':answer})


def two_bases(c,d,dt,preds):
    c['bases'].append({'id':'other','predictions':preds})
    d['contract_sha256']=_digest(c);dt['design_sha256']=_digest(d)


class IdentifiabilityTests(unittest.TestCase):
    def test_structural_ambiguity_with_reserved_witness(self):
        c,d,dt=fixture();p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['status'],'structurally_unattainable')
        w=r['full_validation_mixed_witness']
        self.assertEqual(w['hypothetical_responses'],{'b':0,'c':0})
        self.assertEqual(w['internal_table'],dict.fromkeys('abcd',0))
        self.assertEqual(w['external_table'],{'a':0,'b':0,'c':0,'d':1})
        self.assertIsNone(r['minimum_possible_guarded_positive'])
        self.assertIsNone(r['minimum_adaptive_class_discrimination_cost'])

    def test_optimistic_positive_not_uniform(self):
        c,d,dt=fixture(terms=1);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_possible_guarded_positive'],
                         {'cost':2,'points':['b','c'],'hypothetical_responses':{'b':0,'c':0}})
        self.assertIsNone(r['minimum_fixed_class_discrimination'])
        self.assertEqual(r['candidates_robustly_certifiable_fixed'],2)

    def test_budget_limited_not_impossible(self):
        c,d,dt=fixture(terms=1,vb=1);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['status'],'additional_budget_required')
        self.assertEqual(r['minimum_possible_guarded_positive']['cost'],2)
        self.assertEqual(r['candidates_robustly_certifiable_within_budget'],0)
        self.assertEqual(r['candidates_robustly_certifiable_fixed'],2)

    def test_guard_shadow_blocks_pure_positive(self):
        c,d,dt=fixture(terms=2,pattern={'a':0,'b':None,'c':None});p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['status'],'structurally_unattainable')
        self.assertEqual(r['full_validation_response_counts']['internal_only_guard_blocked'],3)
        self.assertEqual(r['full_validation_guard_block_witness']['surviving_external_pattern_ids'],['ext_a'])
        self.assertIsNone(r['minimum_possible_guarded_positive'])

    def test_noise_distinguishes_existential_from_robust(self):
        c,d,dt=fixture(terms=2,vcap=1);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_possible_guarded_positive']['cost'],2)
        self.assertEqual(r['candidates_with_some_positive_response'],6)
        self.assertEqual(r['candidates_robustly_certifiable_fixed'],0)

    def test_discovery_and_validation_caps_independent(self):
        c,d,dt=fixture(terms=2,dcap=1,vcap=0);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['internal_after_discovery']+r['external_after_discovery'],16)
        self.assertEqual(r['max_validation_errors'],0)

    def test_full_partition_identifiable_cost(self):
        c,d,dt=fixture();two_bases(c,d,dt,{'a':0,'b':0,'c':0,'d':1});p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_fixed_class_discrimination'],{'cost':2,'points':['b','c']})
        self.assertEqual(r['minimum_adaptive_class_discrimination_cost'],2)
        self.assertEqual(r['minimum_adaptive_guarded_discrimination_cost'],2)
        self.assertIsNone(r['full_validation_mixed_witness'])

    def test_class_discrimination_but_guard_impossible(self):
        c,d,dt=fixture(pattern={'a':0,'b':None,'c':None});two_bases(c,d,dt,{'a':0,'b':0,'c':0,'d':1})
        p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_adaptive_class_discrimination_cost'],2)
        self.assertIsNone(r['minimum_adaptive_guarded_discrimination_cost'])

    def test_zero_cost_not_null(self):
        c,d,dt=fixture(terms=2,vb=0);two_bases(c,d,dt,{'a':1,'b':0,'c':0,'d':0});p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['external_after_discovery'],0)
        self.assertEqual(r['minimum_possible_guarded_positive'],{'cost':0,'points':[],'hypothetical_responses':{}})
        self.assertEqual(r['minimum_adaptive_guarded_discrimination_cost'],0)
        self.assertTrue(r['guarded_discrimination_within_budget'])
        self.assertFalse(r['conditional_membership_accepted_by_rule'])

    def test_no_candidate_not_positive(self):
        c,d,dt=fixture();p=replay(c,d,dt,answer=1);r=run(assess,c,d,dt,p)
        self.assertEqual(r['status'],'no_internal_candidate')
        self.assertEqual(r['minimum_adaptive_class_discrimination_cost'],0)
        self.assertIsNone(r['minimum_possible_guarded_positive'])

    def test_unequal_costs_and_no_transfer(self):
        c,d,dt=fixture(terms=2,db=10,vb=1);d['validation']['costs']={'b':4,'c':2};dt['design_sha256']=_digest(d)
        p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_possible_guarded_positive']['cost'],2)
        self.assertEqual(r['minimum_possible_guarded_positive']['points'],['c'])
        self.assertEqual(r['status'],'additional_budget_required')

    def test_pending_discovery_not_reclassified(self):
        c,d,dt=fixture(db=0);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(p['pending_discovery_point_ids'],['a'])
        self.assertEqual(r['validation_point_ids'],['b','c'])
        self.assertEqual(r['internal_after_discovery']+r['external_after_discovery'],16)

    def test_exact_subset_state_count_and_budget(self):
        c,d,dt=fixture(vb=1);p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual((r['subsets_evaluated'],r['affordable_subsets'],r['hypothetical_states_evaluated']),(4,3,9))
        self.assertEqual(sum(r['full_validation_response_counts'].values()),4)

    def test_reject_tampered_proposal_even_repinned(self):
        c,d,dt=fixture();p=replay(c,d,dt);p['candidates']=[]
        with self.assertRaises(ValueError):run(assess,c,d,dt,p)

    def test_reject_unfinished_discovery(self):
        c,d,dt=fixture()
        with self.assertRaises(ValueError):run(assess,c,d,dt,{})

    def test_reject_wrong_pin(self):
        c,d,dt=fixture();p=replay(c,d,dt)
        with self.assertRaises(ValueError):assess(c,_digest(c),d,_digest(d),dt,_digest(dt),p,'0'*64)

    def test_reject_reserved_or_validation_transcript_in_discovery(self):
        for point in ('b','d'):
            c,d,dt=fixture();p=replay(c,d,dt);dt['observations']=[{'point':point,'observed':0}]
            with self.assertRaises(ValueError):run(assess,c,d,dt,p)

    def test_reject_future_data_in_contract_or_design(self):
        for which in ('contract','design'):
            c,d,dt=fixture();p=replay(c,d,dt)
            (c if which=='contract' else d)['validation_outcomes']={'b':0}
            with self.assertRaises(ValueError):run(assess,c,d,dt,p)

    def test_fixed_validation_design_supported_diagnostic_only(self):
        c,d,dt=fixture(terms=1);d['validation']['strategy']='fixed';dt['design_sha256']=_digest(d)
        p=replay(c,d,dt);r=run(assess,c,d,dt,p)
        self.assertEqual(r['minimum_possible_guarded_positive']['cost'],2);self.assertFalse(r['operational_policy_changed'])

    def test_no_mutation_no_promotion_and_reproducibility(self):
        c,d,dt=fixture(terms=2);p=replay(c,d,dt);prior=deepcopy((c,d,dt,p));r=run(assess,c,d,dt,p)
        self.assertEqual(prior,(c,d,dt,p));self.assertEqual(r,run(assess,c,d,dt,p))
        for f in ('scientific_acceptance','conditional_membership_accepted_by_rule','validation_outcomes_used','reserved_outcomes_used',
                  'observations_acquired','new_hypothesis_promoted','hypothesis_truth_verified','policy_chronology_verified',
                  'unknown_probability_estimated','validation_independence_verified','discovery_error_bound_verified','validation_error_bound_verified'):
            self.assertIs(r[f],False)

    def test_adaptive_tree_can_beat_fixed_subsets(self):
        # Synthetic multiplexer over three coordinates: class depends on x then y or z.
        # A fixed distinguishing set needs x,y,z, but adaptive worst cost is 2.
        class Engine:
            costs=(1,1,1);ids=('x','y','z');all_ids=('x','y','z','r')
            remaining=7
            known_mask=sum(1<<w for w in range(16) if ((w>> (2 if w&1 else 1))&1)==0)
            outside_mask=((1<<16)-1)^known_mask
            full=(((1<<16)-1,), (0,))
            def transition(self,state,i,y):
                mask=_word_matches(4,i);mask=mask if y else ((1<<16)-1)^mask
                return _transition(state[0],mask),state[1]
        a=_Analysis(Engine())
        try:
            self.assertEqual(a.adaptive(0,0,False),2);self.assertEqual(a.adaptive(0,0,True),2)
            for seen in (3,5,6):
                self.assertTrue(any(all(a.masks(seen,b)[:2]) for b in range(8) if b&~seen==0))
        finally:a.state.cache_clear();a.adaptive.cache_clear()

    def test_cli_diagnostic_even_if_impossible(self):
        c,d,dt=fixture();p=replay(c,d,dt)
        with tempfile.TemporaryDirectory() as tmp:
            args=[sys.executable,'-m','athenas_zero','assess-structural-identifiability']
            for name,obj in [('contract',c),('design',d),('discovery-transcript',dt),('proposal',p)]:
                f=Path(tmp)/(name+'.json');f.write_text(json.dumps(obj));args+=['--'+name,str(f),'--'+name+'-sha256',_digest(obj)]
            q=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(q.returncode,0,q.stderr)
            self.assertEqual(json.loads(q.stdout)['status'],'structurally_unattainable')
            self.assertEqual(json.loads(q.stdout)['version'],'0.2.32')
            bad=subprocess.run(args[:-1]+['0'*64],capture_output=True,text=True)
            self.assertEqual(bad.returncode,2)


if __name__=='__main__':unittest.main()
