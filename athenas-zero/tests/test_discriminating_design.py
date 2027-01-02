"""E-049 exact prospective redesign; scientific limits, invariants and E-045 replay."""
from copy import deepcopy
from itertools import combinations,product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest

from athenas_zero.discriminating_design import propose,_Pairs,_Portfolio,_schedule
from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.residual_abstention import assess as residual_assess
from athenas_zero.portuguese import _digest
from athenas_zero.induction import read_contract,compile_candidates
from test_countermodel_planning import fixture


def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))


class DiscriminatingDesignTests(unittest.TestCase):
    def test_pair_hamming_mask_exhaustive(self):
        words=(0,1,3,5,9,12,15)
        p=_Pairs(words,4)
        try:
            for mask,cap in product(range(16),range(5)):
                actual=p.near(mask,cap)
                expected=sum(1<<(i*len(words)+j) for i,x in enumerate(words) for j,y in enumerate(words) if ((x^y)&mask).bit_count()<=cap)
                self.assertEqual(actual,expected)
        finally:p.close()

    def test_fixed_schedule_cheapest_then_id_and_no_overspend(self):
        self.assertEqual(_schedule(['c','a','b'],{'a':2,'b':1,'c':2},3),('b','a'))
        self.assertEqual(_schedule(['c','a','b'],{'a':2,'b':1,'c':2},0),())

    def test_immutable_reserved_partition_and_source(self):
        c,d,_=fixture(terms=2,db=1,vb=2)
        d['discovery']['costs']={'a':2};d['validation']['costs']={'b':2,'c':1}
        before=deepcopy((c,d));r=run(propose,c,d);self.assertEqual((c,d),before)
        x=r['recommended_new_template'];cc,dd=x['contract'],x['design']
        self.assertEqual([p for p in cc['points'] if p['role']=='reserved'],[p for p in c['points'] if p['role']=='reserved'])
        self.assertEqual({**dd['discovery']['costs'],**dd['validation']['costs']},{'a':2,'b':2,'c':1})
        self.assertEqual(dd['outside_patterns'],d['outside_patterns'])
        self.assertEqual(dd['discovery']['budget'],1);self.assertEqual(dd['validation']['budget'],2)
        self.assertEqual(cc['bases'],c['bases']);self.assertEqual(cc['features'],c['features'])
        self.assertEqual(_digest(cc),x['contract_sha256']);self.assertEqual(_digest(dd),x['design_sha256'])
        self.assertEqual(dd['contract_sha256'],x['contract_sha256'])

    def test_robust_gain_adversarial_case(self):
        c,d,_=fixture(terms=2,db=1,vb=2)
        d['discovery']['costs']={'a':2};d['validation']['costs']={'b':2,'c':1}
        r=run(propose,c,d)
        self.assertEqual(r['baseline']['guarded_robust_candidate_count'],0)
        self.assertEqual(r['recommended']['guarded_robust_candidate_count'],4)
        self.assertEqual(r['recommended']['discovery_point_ids'],['c'])
        self.assertEqual(r['status'],'scientific_objective_improved')
        self.assertEqual(r['recommended']['confusable_internal_external_pairs'],9)

    def test_exact_full_catalog_counts(self):
        c,d,_=fixture();r=run(propose,c,d)
        self.assertEqual(r['assignments_evaluated'],3)
        self.assertEqual(r['assignments_scientifically_better_than_baseline']+r['assignments_scientifically_equal_to_baseline']+r['assignments_scientifically_worse_than_baseline'],3)
        self.assertEqual(r['fixed_schedule_pairs_evaluated'],3)

    def test_irreducible_reserved_alias(self):
        c,d,_=fixture();r=run(propose,c,d)
        self.assertEqual(r['irreducible_same_observable_pairs'],1)
        self.assertEqual(r['irreducibly_ambiguous_candidate_count'],1)
        self.assertEqual(r['recommended']['confusable_internal_external_pairs'],1)
        self.assertEqual(r['recommended']['guarded_robust_candidate_count'],0)
        self.assertFalse(r['recommended']['universal_class_discrimination_possible'])

    def test_noiseless_full_family_distinguishable(self):
        c,d,_=fixture(terms=2)
        c['bases'].append({'id':'other','predictions':{'a':1,'b':0,'c':0,'d':0}})
        d['contract_sha256']=_digest(c)
        r=run(propose,c,d)
        self.assertEqual(r['grammar_candidate_count'],16)
        self.assertEqual(r['irreducible_same_observable_pairs'],0)
        self.assertEqual(r['recommended']['confusable_internal_external_pairs'],0)
        self.assertIsNone(r['recommended']['mixed_witness'])
        self.assertTrue(r['recommended']['universal_class_discrimination_possible'])
        self.assertFalse(r['recommended']['universal_guarded_discrimination_possible'])

    def test_wildcard_guard_blocks_even_pure_family(self):
        c,d,_=fixture(terms=2,pattern=dict.fromkeys('abc',None))
        c['bases'].append({'id':'other','predictions':{'a':1,'b':0,'c':0,'d':0}})
        d['contract_sha256']=_digest(c)
        r=run(propose,c,d)['recommended']
        self.assertEqual(r['class_pure_robust_candidate_count'],16)
        self.assertEqual(r['guarded_robust_candidate_count'],0)

    def test_two_phase_error_distances_not_pooled(self):
        c,d,_=fixture(terms=0,dcap=1,vcap=0)
        r=run(propose,c,d)['baseline']
        # D single bit completely free, V two fixed bits, reserved bit free.
        self.assertEqual(r['confusion_ball_table_count_per_internal'],4)
        self.assertEqual(r['confusable_internal_external_pairs'],3)

    def test_cota_two_full_radius_limit(self):
        c,d,_=fixture(terms=0,dcap=2,vcap=2)
        r=run(propose,c,d)['recommended']
        self.assertEqual(r['confusion_ball_table_count_per_internal'],16)
        self.assertEqual(r['confusable_internal_external_pairs'],15)

    def test_budget_zero_does_not_transfer(self):
        c,d,_=fixture(terms=0,db=0,vb=10)
        r=run(propose,c,d)['recommended']
        self.assertEqual(r['discovery_schedule'],[]);self.assertEqual(r['discovery_cost'],0)
        self.assertEqual(len(r['validation_schedule']),2)
        self.assertEqual(r['confusion_ball_table_count_per_internal'],4)

    def test_witness_shared_under_caps(self):
        c,d,_=fixture(terms=0,dcap=1,vcap=1)
        w=run(propose,c,d)['recommended']['mixed_witness']
        self.assertNotEqual(w['internal_table'],w['external_table'])
        for phase in ('discovery','validation'):
            resp=w['hypothetical_'+phase+'_responses']
            self.assertNotIn('d',resp)
            for name in ('internal_table','external_table'):
                self.assertLessEqual(sum(w[name][p]!=y for p,y in resp.items()),1)

    def test_baseline_fixed_even_if_minimax_template(self):
        c,d,_=fixture(terms=2)
        d['discovery']['strategy']='minimax';d['validation']['strategy']='minimax'
        r=run(propose,c,d)
        for field in ('baseline_fixed_template','recommended_new_template'):
            for role in ('discovery','validation'):
                self.assertEqual(r[field]['design'][role]['strategy'],'fixed')
        self.assertFalse(r['adaptive_policies_compared'])

    def test_compares_without_mutation_deterministic(self):
        c,d,_=fixture(terms=2);prior=deepcopy((c,d));r=run(propose,c,d)
        self.assertEqual(r,run(propose,c,d));self.assertEqual((c,d),prior)
        for flag in ('operational_policy_changed','experiment_activated','observations_acquired','discovery_outcomes_used',
                     'validation_outcomes_used','reserved_outcomes_used','scientific_acceptance','conditional_membership_accepted_by_rule',
                     'hypothesis_truth_verified','new_hypothesis_promoted','policy_chronology_verified','unknown_probability_estimated'):
            self.assertIs(r[flag],False)

    def test_bad_pins_rejected(self):
        c,d,_=fixture()
        with self.assertRaises(ValueError):propose(c,'0'*64,d,_digest(d))
        with self.assertRaises(ValueError):propose(c,_digest(c),d,'0'*64)

    def test_outcomes_and_transcript_fields_rejected(self):
        for target in ('contract','design'):
            c,d,_=fixture();(c if target=='contract' else d)['observations']={'a':0}
            with self.assertRaises(ValueError):run(propose,c,d)

    def test_pattern_cannot_observe_reserved(self):
        c,d,_=fixture();d['outside_patterns'][0]['predictions']['d']=1
        with self.assertRaises(ValueError):run(propose,c,d)

    def test_invalid_budget_cost_bool_rejected(self):
        for field,value in [('budget',True),('max_errors',-1),('costs',{'a':0})]:
            c,d,_=fixture();d['discovery'][field]=value
            with self.assertRaises(ValueError):run(propose,c,d)

    def test_robust_certificates_match_all_fixed_replays(self):
        for cap in (0,1):
            c,d,_=fixture(terms=2,dcap=cap,vcap=cap)
            r=run(propose,c,d)
            for phase,key in [('baseline','baseline_fixed_template'),('recommended','recommended_new_template')]:
                template=r[key];cc,dd=template['contract'],template['design'];dp=_digest(dd);row=r[phase]
                fs,pts,bases=read_contract(cc,_digest(cc));family=compile_candidates(fs,pts,bases,{},cc['max_degree'],cc['max_terms'],'structured')
                guarded=set()
                for candidate in family:
                    truth=candidate['predictions'];ds=row['discovery_schedule'];vs=row['validation_schedule'];uniform=True
                    for dy,vy in product(product((0,1),repeat=len(ds)),product((0,1),repeat=len(vs))):
                        if sum(truth[p]!=y for p,y in zip(ds,dy))>cap or sum(truth[p]!=y for p,y in zip(vs,vy))>cap:continue
                        dt={'schema':1,'design_sha256':dp,'observations':[{'point':p,'observed':y} for p,y in zip(ds,dy)]}
                        one=run(plan,cc,dd,dt);self.assertIsNotNone(one['proposal'])
                        prop=one['proposal'];vt={'schema':1,'design_sha256':one['validation_binding_sha256'],'observations':[{'point':p,'observed':y} for p,y in zip(vs,vy)]}
                        v=run(plan_validation,cc,dd,dt,prop,vt);self.assertIsNone(v['next_observation'])
                        policy={'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':dp,'mode':'residual_guarded'}
                        result=run(residual_assess,cc,dd,dt,prop,vt,policy)
                        uniform&=result['conditional_membership_accepted_by_rule']
                    if uniform:guarded.add(candidate['id'])
                self.assertEqual(guarded,set(row['guarded_robust_candidate_ids']))

    def test_cli_valid_and_invalid(self):
        c,d,_=fixture()
        with tempfile.TemporaryDirectory() as directory:
            args=[sys.executable,'-m','athenas_zero','propose-discriminating-design']
            for name,obj in [('contract',c),('design',d)]:
                p=Path(directory)/(name+'.json');p.write_text(json.dumps(obj));args+=['--'+name,str(p),'--'+name+'-sha256',_digest(obj)]
            q=subprocess.run(args,capture_output=True,text=True)
            self.assertEqual(q.returncode,0,q.stderr);r=json.loads(q.stdout)
            self.assertEqual(r['version'],'0.2.41');self.assertFalse(r['experiment_activated'])
            self.assertEqual(subprocess.run(args[:-1]+['0'*64],capture_output=True).returncode,2)

    def test_identical_score_tie_is_deterministic(self):
        c,d,_=fixture()
        r=run(propose,c,d)
        self.assertEqual(r['status'],'no_scientific_or_cost_improvement')
        self.assertEqual(r['recommended']['discovery_point_ids'],['a'])

    def test_direct_pair_count_for_all_small_assignments(self):
        c,d,_=fixture(terms=2,dcap=1,vcap=0);p=_Portfolio(c,_digest(c),d,_digest(d))
        try:
            for dis in combinations(p.visible,len(p.roles['discovery'])):
                row=p.row(dis);ds=row['discovery_schedule'];vs=row['validation_schedule']
                ext=0
                for known in p.words:
                    for w in range(1<<p.n):
                        if w in p.known:continue
                        if sum(bool((known^w)&(1<<p.index[x])) for x in ds)<=2*p.dc and sum(bool((known^w)&(1<<p.index[x])) for x in vs)<=2*p.vc:ext+=1
                self.assertEqual(ext,row['confusable_internal_external_pairs'])
        finally:p.close()


if __name__=='__main__':unittest.main()
