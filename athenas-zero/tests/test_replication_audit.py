"""E-054 strict prospective replication matrix, conditional conflict, controls, and limits."""
from copy import deepcopy
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from itertools import product

from athenas_zero.replication_audit import assess,read_design
from athenas_zero.portuguese import _digest
from test_countermodel_planning import fixture,run


def design(c,caps=None):
    caps=caps or [{'discovery':0,'validation':0} for _ in range(2)]
    sources=[{'id':f's{i}','max_errors':m} for i,m in enumerate(caps)]
    controls=[{'id':f'ctrl_{p[0]}{v}','phase':p,'expected':v} for p in ('discovery','validation') for v in (0,1)]
    schedule=[]
    for phase in ('discovery','validation'):
        targets=[('point',x['id']) for x in c['points'] if x['role']==phase]+[('control',x['id']) for x in controls if x['phase']==phase]
        for k,t in targets:
            for s in sources:
                schedule.append({'id':f'm{len(schedule):02d}','source':s['id'],'phase':phase,'kind':k,'target':t,'cost':1})
    return {'schema':1,'kind':'replicated_evidence_audit_design','contract_sha256':_digest(c),'primary_source':'s0',
            'sources':sources,'controls':controls,'schedule':schedule,'budget':len(schedule)}


def example(caps=None,flips=(),prefix=None):
    c,_,_=fixture();d=design(c,caps);controls={x['id']:x['expected'] for x in d['controls']}
    t={'schema':1,'design_sha256':_digest(d),'observations':[
        {'measurement_id':x['id'],'observed':(controls[x['target']] if x['kind']=='control' else 0)^int((x['source'],x['target']) in flips)}
        for x in d['schedule'][:prefix]]}
    return c,d,t


def complete(*args):return run(assess,*args)


class ReplicationAuditTests(unittest.TestCase):
    def test_clean_not_verification(self):
        r=complete(*example());self.assertEqual(r['status'],'no_contradiction_detected')
        for z in r['views'].values():
            self.assertEqual(z['compatible_observable_assignment_count'],1)
            self.assertEqual(z['compatible_full_table_count'],2)
            self.assertFalse(z['contradiction'])
            self.assertEqual(z['minimum_relaxation_witness'],dict.fromkeys('abc',0))
        self.assertIsNone(r['terminal_conflict_certificate_sha256'])
        self.assertFalse(r['error_bounds_verified']);self.assertFalse(r['source_independence_verified'])

    def test_empty_prefix_preserves_all_tables_and_recommends_only_next(self):
        c,d,t=example(prefix=0);r=complete(c,d,t)
        self.assertEqual(r['status'],'await_measurements');self.assertEqual(r['next_observation'],d['schedule'][0])
        self.assertEqual(r['views']['replicated_with_controls']['compatible_full_table_count'],16)
        self.assertEqual(r['spent'],0);self.assertEqual(r['balance'],d['budget'])

    def test_replication_flags_conflicting_point(self):
        r=complete(*example(flips=[('s0','a')]))
        self.assertFalse(r['views']['primary_points_only']['contradiction'])
        self.assertTrue(r['views']['replicated_points']['contradiction'])
        z=r['views']['replicated_with_controls']
        self.assertEqual(z['minimum_total_cap_excess'],1)
        self.assertEqual(z['conflict_core'],[{'phase':'discovery','source':'s0'},{'phase':'discovery','source':'s1'}])
        self.assertEqual(sum(x['conditionally_conflicting_given_other_bounds'] for x in z['lanes']),2)
        self.assertFalse(r['source_fault_attributed'])

    def test_controls_detect_but_do_not_attribute_source_fault(self):
        r=complete(*example(flips=[('s0','ctrl_d0')]))
        self.assertFalse(r['views']['replicated_points']['contradiction'])
        z=r['views']['replicated_with_controls']
        self.assertEqual(z['conflict_core'],[{'phase':'discovery','source':'s0'}])
        self.assertEqual(z['minimum_total_cap_excess'],1)
        self.assertFalse(r['control_truth_verified']);self.assertFalse(r['source_fault_attributed'])

    def test_shared_bias_is_invisible_to_audit(self):
        r=complete(*example(flips=[('s0','a'),('s1','a')]))
        self.assertEqual(r['status'],'no_contradiction_detected')
        self.assertEqual(r['views']['replicated_with_controls']['minimum_relaxation_witness']['a'],1)
        self.assertFalse(r['stable_target_verified'])

    def test_controls_consume_lane_cap(self):
        caps=[{'discovery':1,'validation':0},{'discovery':0,'validation':0}]
        self.assertFalse(complete(*example(caps,flips=[('s0','ctrl_d0')]))['conditional_conflict_detected'])
        r=complete(*example(caps,flips=[('s0','a'),('s0','ctrl_d0')]))
        self.assertFalse(r['views']['replicated_points']['contradiction'])
        self.assertTrue(r['views']['replicated_with_controls']['contradiction'])

    def test_source_pooling_and_phase_pooling_are_only_diagnostics(self):
        caps=[{'discovery':0,'validation':2},{'discovery':2,'validation':2}]
        r=complete(*example(caps,flips=[('s0','ctrl_d0')]))
        z=r['views']['replicated_with_controls'];self.assertTrue(z['contradiction'])
        self.assertTrue(z['phase_pooled_diagnostic_consistent']);self.assertTrue(z['global_pooled_diagnostic_consistent'])
        self.assertFalse(z['pooling_authorized'])

    def test_no_cross_phase_transfer(self):
        caps=[{'discovery':0,'validation':2},{'discovery':0,'validation':2}]
        z=complete(*example(caps,flips=[('s0','ctrl_d0')]))['views']['replicated_with_controls']
        self.assertTrue(z['contradiction'])
        self.assertFalse(z['phase_pooled_diagnostic_consistent']);self.assertTrue(z['global_pooled_diagnostic_consistent'])

    def test_heterogeneous_caps_allow_legitimate_discrepancy(self):
        caps=[{'discovery':1,'validation':1},{'discovery':0,'validation':0}]
        z=complete(*example(caps,flips=[('s0','a'),('s0','b')]))
        self.assertFalse(z['conditional_conflict_detected'])
        self.assertEqual(z['views']['replicated_with_controls']['minimum_relaxation_witness'],dict.fromkeys('abc',0))

    def test_conditional_conflict_not_single_source_attribution(self):
        caps=[{'discovery':0,'validation':0} for _ in range(3)]
        r=complete(*example(caps,flips=[('s0','a')]))
        z=r['views']['replicated_with_controls']
        self.assertEqual(len(z['conflict_core']),2)
        self.assertIn({'phase':'discovery','source':'s0'},z['conflict_core'])
        self.assertFalse(r['source_fault_attributed'])

    def test_empty_intersection_due_two_separate_conflicts(self):
        z=complete(*example(flips=[('s0','a'),('s0','b')]))['views']['replicated_with_controls']
        self.assertEqual(z['minimum_total_cap_excess'],2)
        self.assertFalse(any(x['conditionally_conflicting_given_other_bounds'] for x in z['lanes']))
        self.assertTrue(z['conflict_core'])

    def test_prefix_conflict_no_terminal_certificate(self):
        c,d,t=example(flips=[('s0','a')],prefix=2)
        r=complete(c,d,t);self.assertTrue(r['conditional_conflict_detected'])
        self.assertEqual(r['status'],'await_measurements');self.assertIsNone(r['terminal_conflict_certificate_sha256'])
        self.assertEqual(r['next_observation'],d['schedule'][2])

    def test_conflict_certificate_bound_to_inputs(self):
        c,d,t=example(flips=[('s0','a')]);r=complete(c,d,t)
        pins={'contract_sha256':_digest(c),'audit_design_sha256':_digest(d),'audit_transcript_sha256':_digest(t)}
        self.assertEqual(r['terminal_conflict_certificate_sha256'],_digest({'schema':1,'kind':'conditional_replication_conflict',**pins,
                                                                            'view':r['views']['replicated_with_controls']}))
        self.assertEqual(r,complete(c,d,t))

    def test_witness_discrepancy_excess_matches_lanes_and_no_reserved(self):
        z=complete(*example(flips=[('s0','a'),('s0','ctrl_d0')]))['views']['replicated_with_controls']
        self.assertEqual(z['minimum_total_cap_excess'],sum(x['minimum_relaxation_witness_excess'] for x in z['lanes']))
        self.assertEqual(z['minimum_relaxation_witness_total_discrepancies'],sum(x['minimum_relaxation_witness_discrepancies'] for x in z['lanes']))
        self.assertNotIn('d',z['minimum_relaxation_witness'])

    def test_matrix_requires_reserved_exclusion(self):
        c,d,t=example();d['schedule'][0]['target']='d'
        with self.assertRaises(ValueError):run(read_design,c,d)
        c,d,t=example();d['controls'][0]['id']='d'
        with self.assertRaises(ValueError):run(read_design,c,d)

    def test_matrix_rejects_missing_duplicate_and_wrong_phase(self):
        for variant in ('missing','duplicate_id','duplicate_pair','wrong_phase','wrong_order','unknown_source','invalid_cost'):
            c,d,t=example()
            if variant=='missing':d['schedule'].pop()
            elif variant=='duplicate_id':d['schedule'][1]['id']=d['schedule'][0]['id']
            elif variant=='duplicate_pair':d['schedule'][1]['source']=d['schedule'][0]['source']
            elif variant=='wrong_phase':d['schedule'][0]['phase']='validation'
            elif variant=='wrong_order':d['schedule'][0],d['schedule'][-1]=d['schedule'][-1],d['schedule'][0]
            elif variant=='unknown_source':d['schedule'][0]['source']='unknown'
            else:d['schedule'][0]['cost']=True
            with self.subTest(variant=variant),self.assertRaises(ValueError):run(read_design,c,d)

    def test_budget_primary_source_and_two_polarities(self):
        for k in ('budget','primary','polarity','cap','bool','extra'):
            c,d,t=example()
            if k=='budget':d['budget']-=1
            elif k=='primary':d['primary_source']='unknown'
            elif k=='polarity':d['controls'][0]['expected']=1
            elif k=='cap':d['sources'][0]['max_errors']['discovery']=3
            elif k=='bool':d['controls'][0]['expected']=False
            else:d['future_outcomes']={'d':1}
            with self.subTest(k=k),self.assertRaises(ValueError):run(read_design,c,d)

    def test_wrong_pins_and_repinned_design_rejected(self):
        args=example();pairs=[x for obj in args for x in (obj,_digest(obj))]
        for i in (1,3,5):
            p=pairs.copy();p[i]='0'*64
            with self.assertRaises(ValueError):assess(*p)
        c,d,t=args;d['sources'][0]['max_errors']['discovery']=1
        with self.assertRaises(ValueError):complete(c,d,t)

    def test_bad_transcript_ids_values_order_and_future_fields(self):
        for kind in ('order','nonbinary','bool','extra','too_long','duplicate','reserve'):
            c,d,t=example()
            if kind=='order':t['observations'][0],t['observations'][1]=t['observations'][1],t['observations'][0]
            elif kind=='nonbinary':t['observations'][0]['observed']=2
            elif kind=='bool':t['observations'][0]['observed']=True
            elif kind=='extra':t['observations'][0]['source']='s0'
            elif kind=='too_long':t['observations'].append(t['observations'][0])
            elif kind=='duplicate':t['observations'][1]=t['observations'][0]
            else:t['reserved_outcomes']={'d':1}
            with self.subTest(kind=kind),self.assertRaises(ValueError):complete(c,d,t)

    def test_no_contract_reclassification_or_mutation(self):
        args=example(flips=[('s0','a')]);before=deepcopy(args)
        r=complete(*args);self.assertEqual(args,before)
        for k in ('source_fault_attributed','error_bounds_verified','control_truth_verified','source_independence_verified',
                  'stable_target_verified','policy_chronology_verified','reserved_outcomes_used','observations_acquired',
                  'previous_contract_reclassified','prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted'):
            self.assertIs(r[k],False)

    def test_all_binary_disagreements_under_zero_caps(self):
        for v in product((0,1),repeat=2):
            flips=[(f's{i}','a') for i,y in enumerate(v) if y]
            r=complete(*example(flips=flips))
            self.assertEqual(r['conditional_conflict_detected'],v[0]!=v[1])

    def test_cli_valid_and_invalid(self):
        args=example(flips=[('s0','a')])
        with tempfile.TemporaryDirectory() as directory:
            cmd=[sys.executable,'-m','athenas_zero','assess-replication-audit']
            for name,obj in zip(('contract','design','transcript'),args):
                path=Path(directory)/(name+'.json');path.write_text(json.dumps(obj));cmd+=['--'+name,str(path),'--'+name+'-sha256',_digest(obj)]
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);output=json.loads(r.stdout)
            self.assertEqual(output['version'],'0.2.36');self.assertEqual(output['status'],'premises_contested_conditionally')
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
