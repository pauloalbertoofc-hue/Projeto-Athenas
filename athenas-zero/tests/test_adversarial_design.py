"""E-060 robust design, pair overlap, fixed schedules and safety guards."""
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from athenas_zero.adversarial_design import prepare,assess,MODES,GUARDS,_constraints,_separated
from athenas_zero.adversarial_certification import prepare as old_prepare,assess as old_assess
from athenas_zero.portuguese import _digest
from test_countermodel_planning import run

DATA=Path(__file__).resolve().parents[1]/'data'/'adversarial_design_v1'
CASES=json.loads((DATA/'cases_calibration.json').read_text())
OUTCOMES=json.loads((DATA/'outcomes_calibration.json').read_text())


def fixture(mode='robust_optimal',size=2):
    c=deepcopy(next(x for x in CASES if x['size']==size))
    return (*[c[k] for k in ('contract','design','policy','envelope','extension')],c['strategies'][mode])


def transcript(a,scenario='forged_contrasts',prefix=None):
    p=run(prepare,*a);case=next(x for x in CASES if x['contract']==a[0])
    values=OUTCOMES[case['id']][scenario]
    obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]}
         for e in p['binding']['schedule'][:prefix]]
    return {'schema':1,'binding_sha256':p['binding_sha256'],'observations':obs}


def check(mode='robust_optimal',size=2,scenario='forged_contrasts',prefix=None):
    a=fixture(mode,size);return run(assess,*a,transcript(a,scenario,prefix))


class AdversarialDesignTests(unittest.TestCase):
    def test_pair_erasure_two_rival_sets(self):
        # A erases one bit, B erases the other; they can explain common response.
        requirements=_constraints(0b11,(),(0b11,),0)
        self.assertFalse(_separated(0b11,requirements))

    def test_pair_separation_requires_new_non_erased_bit(self):
        r=_constraints(0b111,(),(0b11,0b101,0b110),0)
        self.assertTrue(_separated(0b111,r));self.assertFalse(_separated(0b011,r))

    def test_old_local_hamming_boundary(self):
        # Two residual differences with k=1 permit common response; three do not.
        self.assertFalse(_separated(0,_constraints(0b11,((0b111,1),),(0,),3)))
        self.assertTrue(_separated(0,_constraints(0b111,((0b111,1),),(0,),3)))

    def test_old_already_separated(self):
        self.assertTrue(_separated(0,_constraints(1,((1,0),),(0,),1)))

    def test_robust_frontier(self):
        p=run(prepare,*fixture())
        self.assertEqual(p['critical_pairs_total'],168)
        self.assertEqual(p['robust_critical_pairs_separated'],82)
        self.assertEqual(p['robust_all_pairs_separated'],150)
        self.assertEqual(p['binding']['selected_ids'],['alt_c0','alt_c1','alt_c2','alt_c3'])
        self.assertEqual(p['robust_frontier'][-1]['critical_pairs_separated'],82)

    def test_ordinary_equal_cost(self):
        a=run(prepare,*fixture('ordinary_fixed'));b=run(prepare,*fixture())
        self.assertEqual(a['additional_cost'],b['additional_cost'])
        self.assertEqual(a['robust_critical_pairs_separated'],0)
        self.assertEqual(b['failure_budget'],2)

    def test_zero_failure_strategy_not_robust(self):
        p=run(prepare,*fixture('zero_failure_optimal'));r=run(prepare,*fixture())
        self.assertGreater(p['zero_failure_critical_pairs_separated'],r['zero_failure_critical_pairs_separated'])
        self.assertLess(p['robust_critical_pairs_separated'],r['robust_critical_pairs_separated'])

    def test_base_schedule_preserved(self):
        a=fixture();p=run(prepare,*a);old=run(old_prepare,*a[:4]);schedule=old['binding']['schedule']
        self.assertEqual(p['binding']['schedule'][:len(schedule)],schedule)
        self.assertTrue(all(e['phase']=='validation' and e['kind']=='additional' for e in p['binding']['schedule'][len(schedule):]))

    def test_base_only_equivalence(self):
        a=fixture('base_only');p=run(prepare,*a);t=transcript(a);old=run(old_prepare,*a[:4])
        r=run(assess,*a,t);q=run(old_assess,*a[:4],{**t,'binding_sha256':old['binding_sha256']})
        self.assertEqual(r['properties'],q['budget_frontier'][-1]['properties'])
        self.assertEqual(r['compatible_quadruple_count'],q['budget_frontier'][-1]['compatible_quadruple_count'])
        self.assertEqual(p['additional_cost'],0)

    def test_pair_witness_count(self):
        p=run(prepare,*fixture());w=p['unseparated_critical_pair_witnesses']
        self.assertEqual(len(w),p['critical_pairs_total']-p['robust_critical_pairs_separated'])
        self.assertEqual(len({(tuple(x['left']),tuple(x['right'])) for x in w}),len(w))

    def test_forgeries_still_keep_truth(self):
        r=check();self.assertTrue(r['complete'])
        self.assertNotEqual(r['status'],'no_compatible_model')
        pairs=[(s['topology_id'],s['channel_id'],p['bias_id'],p['reference_id']) for s in r['states'] for p in s['compatible_base_pairs']]
        self.assertIn(('nominal','intact','no_bias','bad_a'),pairs)

    def test_double_new_group_faults_keep_truth(self):
        r=check(scenario='new_paths_double')
        pairs=[(s['topology_id'],s['channel_id'],p['bias_id'],p['reference_id']) for s in r['states'] for p in s['compatible_base_pairs']]
        self.assertIn(('hidden_shared','flip_primary','bias_a','valid_reference'),pairs)

    def test_prefix_waits_for_additional(self):
        a=fixture();k=len(run(old_prepare,*a[:4])['binding']['schedule'])
        r=run(assess,*a,transcript(a,prefix=k))
        self.assertEqual(r['status'],'await_measurements')
        self.assertEqual(set(r['properties'].values()),{'await_measurements'})
        self.assertEqual(r['next_observation']['kind'],'additional')
        self.assertIsNone(r['terminal_certification_sha256'])

    def test_contradictory_base_is_conflict(self):
        r=check(scenario='point_overflow')
        self.assertEqual(r['status'],'no_compatible_model')
        self.assertEqual(set(r['properties'].values()),{'no_compatible_model'})

    def test_guards(self):
        r=check();self.assertFalse(any(r[k] for k in GUARDS));self.assertIsNotNone(r['terminal_certification_sha256'])

    def invalid(self,fn):
        a=fixture();fn(a[4]);a[5]['extension_sha256']=_digest(a[4])
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_reject_wrong_prior_binding(self):
        self.invalid(lambda x:x.update(adversarial_binding_sha256='0'*64))

    def test_reject_unknown_group_reference(self):
        self.invalid(lambda x:x['candidates'][0].update(group_ids=['foreign']))

    def test_reject_empty_group_membership(self):
        self.invalid(lambda x:x['candidates'][0].update(group_ids=[]))

    def test_reject_bad_group_cost(self):
        self.invalid(lambda x:x['groups'][0].update(cost=True))

    def test_reject_group_collision(self):
        self.invalid(lambda x:x['groups'][0].update(id='marker_d'))

    def test_reject_duplicate_candidate(self):
        self.invalid(lambda x:x['candidates'][0].update(id=x['candidates'][1]['id']))

    def test_reject_unselected_marker(self):
        self.invalid(lambda x:x['candidates'][0].update(target='unknown'))

    def test_reject_biased_intact_candidate(self):
        self.invalid(lambda x:x['candidates'][0].update(channel_flips=['intact']))

    def test_reject_bad_challenge_bit(self):
        self.invalid(lambda x:x['candidates'][-1].update(expected=True))

    def test_reject_unaffordable_ordinary(self):
        self.invalid(lambda x:x.update(acquisition_budget=3))

    def test_reject_bad_strategy_pin(self):
        a=fixture();a[5]['extension_sha256']='0'*64
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_reject_all_bad_hashes(self):
        a=fixture();t=transcript(a);params=[v for o in (*a,t) for v in (o,_digest(o))]
        for i in range(1,len(params),2):
            q=params.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)

    def test_reject_transcript_wrong_strategy(self):
        a=fixture();t=transcript(a);b=fixture('ordinary_fixed')
        with self.assertRaises(ValueError):run(assess,*b,t)

    def test_reject_reordered_or_boolean_observations(self):
        a=fixture();t=transcript(a)
        for kind in ('reverse','bool'):
            q=deepcopy(t)
            if kind=='reverse':q['observations'].reverse()
            else:q['observations'][0]['observed']=True
            with self.assertRaises(ValueError):run(assess,*a,q)

    def test_cli(self):
        a=fixture();t=transcript(a)
        with tempfile.TemporaryDirectory() as tmp:
            args=[]
            for n,o in zip(('contract','design','policy','envelope','extension','strategy','transcript'),(*a,t)):
                p=Path(tmp)/f'{n}.json';p.write_text(json.dumps(o));args+=['--'+n,str(p),'--'+n+'-sha256',_digest(o)]
            r=subprocess.run([sys.executable,'-m','athenas_zero','assess-adversarial-design',*args],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);out=json.loads(r.stdout)
            self.assertEqual(out['version'],'0.2.42');self.assertEqual(out['properties'],run(assess,*a,t)['properties'])


if __name__=='__main__':unittest.main()
