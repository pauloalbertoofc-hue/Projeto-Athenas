"""E-061 structural rivals, cross-structure overlap, replay and guards."""
import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from athenas_zero.structural_robustness import prepare,assess,GUARDS,_unions
from athenas_zero.adversarial_design import prepare as old_prepare,assess as old_assess,_constraints,_separated
from athenas_zero.portuguese import _digest
from test_countermodel_planning import run

DATA=Path(__file__).resolve().parents[1]/'data'/'structural_robustness_v1'
CASES=json.loads((DATA/'cases_calibration.json').read_text());OUT=json.loads((DATA/'outcomes_calibration.json').read_text())


def fixture(mode='full_optimal',size=2):
    c=deepcopy(next(z for z in CASES if z['size']==size))
    return (*[c[k] for k in ('contract','design','policy','envelope','extension','catalog')],c['strategies'][mode])


def transcript(a,scenario='unmodeled_common_mode',prefix=None):
    p=run(prepare,*a);case=next(c for c in CASES if c['contract']==a[0]);values=OUT[case['id']][scenario]
    obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]}
         for e in p['binding']['schedule'][:prefix]]
    return {'schema':1,'binding_sha256':p['binding_sha256'],'observations':obs}


def check(mode='full_optimal',size=2,scenario='unmodeled_common_mode',prefix=None):
    a=fixture(mode,size);return run(assess,*a,transcript(a,scenario,prefix))


def quadruples(r):
    return {(s['topology_id'],s['channel_id'],p['bias_id'],p['reference_id']) for s in r['states'] for p in s['compatible_base_pairs']}


class StructuralRobustnessTests(unittest.TestCase):
    def test_cross_structure_mathematical_counterexample(self):
        # Each model can erase only its own bit, making 00/11 disjoint within
        # either model, but a left failure in A and right failure in B overlap.
        a=((0,(),0),(1,('left',),1));b=((0,(),0),(1,('right',),2))
        for s,rows in (('a',a),('b',b)):
            masks,_=_unions({s:rows});self.assertTrue(_separated(3,_constraints(3,(),masks,0)))
        masks,w=_unions({'a':a,'b':b});self.assertFalse(_separated(3,_constraints(3,(),masks,0)))
        self.assertEqual({w[3][0][0],w[3][1][0]},{'a','b'})

    def test_separated_fixed_matches_old_design(self):
        a=fixture('separated_fixed');p=run(prepare,*a)
        op={'schema':1,'kind':'adversarial_design_strategy','extension_sha256':_digest(a[4]),'mode':'robust_optimal'}
        old=run(old_prepare,*a[:5],op)
        self.assertEqual(p['binding']['schedule'],old['binding']['schedule'])
        self.assertEqual(p['union_critical_pairs_separated'],82)

    def test_partial_fixed_exposes_cross_overlaps(self):
        p=run(prepare,*fixture('partial_fixed'))
        self.assertEqual(p['cross_structure_only_overlap_critical_pairs'],27)
        self.assertEqual(p['union_critical_pairs_separated'],41)
        self.assertEqual(p['per_structure_separation']['paired_left']['critical_pairs_separated'],68)

    def test_cross_witness_uses_distinct_structures(self):
        p=run(prepare,*fixture('partial_fixed',size=3))
        w=p['unseparated_critical_pair_witnesses']
        self.assertTrue(any(v['left_structure']!=v['right_structure'] for v in w))
        self.assertEqual(len(w),168-p['union_critical_pairs_separated'])

    def test_partial_optimal_recovers_margin_at_same_cost(self):
        a=run(prepare,*fixture('partial_fixed'));b=run(prepare,*fixture('partial_optimal'))
        self.assertEqual(a['additional_cost'],b['additional_cost'])
        self.assertEqual(b['union_critical_pairs_separated'],77)
        self.assertEqual(b['cross_structure_only_overlap_critical_pairs'],0)

    def test_full_optimal_recovers_some_margin(self):
        a=run(prepare,*fixture('full_fixed',size=3));b=run(prepare,*fixture('full_optimal',size=3))
        self.assertEqual(a['additional_cost'],b['additional_cost'])
        self.assertEqual((a['union_critical_pairs_separated'],b['union_critical_pairs_separated']),(29,45))

    def test_full_scope_optimizes_different_signals(self):
        p=run(prepare,*fixture());self.assertEqual(p['binding']['selected_ids'],['alt_c0','alt_c2','alt_d0','alt_d1'])
        self.assertEqual(p['frontier'][-1]['critical_pairs_separated'],53)

    def test_same_failure_budget(self):
        for mode in ('separated_fixed','partial_fixed','partial_optimal','full_fixed','full_optimal'):
            p=run(prepare,*fixture(mode));self.assertEqual(p['failure_budget'],2);self.assertEqual(p['additional_cost'],4)

    def test_full_fixed_keeps_common_mode_truth(self):
        old=check('separated_fixed');new=check('full_fixed');truth=('nominal','intact','no_bias','valid_reference')
        self.assertNotIn(truth,quadruples(old));self.assertIn(truth,quadruples(new))
        self.assertEqual(old['properties']['channel_compromise'],'certified_true')
        self.assertEqual(new['properties']['channel_compromise'],'ambiguous')

    def test_full_optimal_keeps_common_mode_truth(self):
        r=check();self.assertIn(('nominal','intact','no_bias','valid_reference'),quadruples(r))
        self.assertIn('common',r['compatible_structure_ids'])

    def test_pair_modes_keep_actual_truth(self):
        for scenario in ('left_plus_new','right_plus_new'):
            r=check('partial_optimal',scenario=scenario)
            self.assertIn(('nominal','intact','no_bias','valid_reference'),quadruples(r))

    def test_monotone_fixed_scope(self):
        qs=[quadruples(check(m,scenario='left_plus_new')) for m in ('separated_fixed','partial_fixed','full_fixed')]
        self.assertTrue(qs[0]<=qs[1]<=qs[2])

    def test_single_structure_replay_equivalence(self):
        a=fixture('separated_fixed');t=transcript(a,'new_paths_double')
        strat={'schema':1,'kind':'adversarial_design_strategy','extension_sha256':_digest(a[4]),'mode':'robust_optimal'}
        p=run(old_prepare,*a[:5],strat);z=run(old_assess,*a[:5],strat,{**t,'binding_sha256':p['binding_sha256']})
        r=run(assess,*a,t);self.assertEqual(r['properties'],z['properties'])
        self.assertEqual(r['compatible_quadruple_count'],z['compatible_quadruple_count'])

    def test_no_double_count_across_structures(self):
        r=check('full_fixed',scenario='hidden_shared__flip_primary__bias_a__valid_reference__clean')
        n=r['compatible_quadruple_count'];self.assertGreater(n,0)
        self.assertEqual(n,len(quadruples(r)))
        self.assertGreater(sum(q['compatible_quadruple_count'] for q in r['per_structure_results'].values()),n)

    def test_prefix_not_certified(self):
        r=check(prefix=0);self.assertEqual(r['status'],'await_measurements')
        self.assertEqual(set(r['properties'].values()),{'await_measurements'})
        self.assertIsNone(r['terminal_certification_sha256'])
        self.assertTrue(all(set(s['properties'].values())=={'await_measurements'} for s in r['per_structure_results'].values()))

    def test_conflicting_base_no_vacuity(self):
        r=check(scenario='point_overflow');self.assertEqual(r['status'],'no_compatible_model')
        self.assertEqual(set(r['properties'].values()),{'no_compatible_model'})
        self.assertEqual(r['compatible_structure_ids'],[])

    def test_guards(self):
        r=check();self.assertTrue(r['terminal_certification_sha256']);self.assertFalse(any(r[k] for k in GUARDS))

    def invalid(self,fn):
        a=fixture();fn(a[5]);a[6]['catalog_sha256']=_digest(a[5])
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_reject_catalog_wrong_extension(self):
        self.invalid(lambda c:c.update(extension_sha256='0'*64))

    def test_reject_no_separated(self):
        self.invalid(lambda c:c['structures'].pop(0))

    def test_reject_duplicate_structure(self):
        self.invalid(lambda c:c['structures'].append(deepcopy(c['structures'][1])))

    def test_reject_duplicate_definition(self):
        def mutate(c):
            s=deepcopy(c['structures'][1]);s['id']='alias';s['added_groups'][0]['id']='alias_group';c['structures'].append(s)
        self.invalid(mutate)

    def test_reject_unknown_candidate(self):
        self.invalid(lambda c:c['structures'][1]['added_groups'][0].update(targets=['alt_c0','x']))

    def test_reject_ordinary_erasure(self):
        self.invalid(lambda c:c['structures'][1]['added_groups'][0].update(targets=['alt_c0','ordinary0']))

    def test_reject_not_cross_path(self):
        self.invalid(lambda c:c['structures'][1]['added_groups'][0].update(targets=['alt_c0','alt_d0']))

    def test_reject_boolean_cost(self):
        self.invalid(lambda c:c['structures'][1]['added_groups'][0].update(cost=True))

    def test_reject_existing_group_name(self):
        self.invalid(lambda c:c['structures'][1]['added_groups'][0].update(id='alt0'))

    def test_reject_active_ids_without_base(self):
        a=fixture();a[6]['structure_ids']=['common']
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_reject_unknown_active_structure(self):
        a=fixture();a[6]['structure_ids']=['separated','z']
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_all_pins(self):
        a=fixture();t=transcript(a);args=[v for obj in (*a,t) for v in (obj,_digest(obj))]
        for i in range(1,len(args),2):
            v=args.copy();v[i]='0'*64
            with self.assertRaises(ValueError):assess(*v)

    def test_reject_other_scope_binding(self):
        a=fixture('full_fixed');b=fixture('separated_fixed');t=transcript(a)
        with self.assertRaises(ValueError):run(assess,*b,t)

    def test_reject_invalid_transcript(self):
        a=fixture()
        for bad in ('bool','order','extra'):
            t=transcript(a)
            if bad=='bool':t['observations'][0]['observed']=True
            elif bad=='order':t['observations'].reverse()
            else:t['observations'].append(t['observations'][0])
            with self.assertRaises(ValueError):run(assess,*a,t)

    def test_cli(self):
        a=fixture();t=transcript(a)
        with tempfile.TemporaryDirectory() as tmp:
            args=[]
            for n,o in zip(('contract','design','policy','envelope','extension','catalog','strategy','transcript'),(*a,t)):
                p=Path(tmp)/f'{n}.json';p.write_text(json.dumps(o));args+=['--'+n,str(p),'--'+n+'-sha256',_digest(o)]
            r=subprocess.run([sys.executable,'-m','athenas_zero','assess-structural-robustness',*args],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);out=json.loads(r.stdout)
            self.assertEqual(out['version'],'0.2.41');self.assertEqual(out['properties'],run(assess,*a,t)['properties'])


if __name__=='__main__':unittest.main()
