"""E-056 conditional reference/measurement attribution, pinning and adversarial tests."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from athenas_zero.portuguese import _digest
from athenas_zero.reference_audit import prepare, assess
from test_countermodel_planning import run
from test_shared_bias_controls import example as e055_example


def fixture(mode='diverse', cap=0, extra=False):
    c,bd,bp=e055_example(cap=cap,budget=3 if extra else 1,extra=extra)
    from athenas_zero.shared_bias_controls import prepare as prep
    selected=run(prep,c,bd,bp)['selected_control_ids']
    bias_ids=sorted(x['id'] for x in bd['profiles'] if x['control_flips'])
    d={'schema':1,'kind':'reference_audit_design','contract_sha256':_digest(c),
       'base_design':bd,'base_policy':bp,'reference_profiles':[
           {'id':'valid_reference','control_flips':[]},{'id':'bad','control_flips':selected or ['ctl1']}],
       'mechanisms':[{'id':r,'max_errors':{'discovery':cap,'validation':0}} for r in ('shared','diverse')],
       'checks':[{'id':r+'_'+t,'target':t,'mechanism':r,'bias_profiles':bias_ids if r=='shared' else [],
                  'role':r,'cost':1} for r in ('shared','diverse') for t in selected],
       'check_budget':len(selected)}
    p={'schema':1,'kind':'reference_audit_policy','design_sha256':_digest(d),'mode':mode}
    return c,d,p


def transcript(args,b='no_bias',r='valid_reference',local=(),hidden=False,prefix=None):
    c,d,p=args; plan=run(prepare,*args)
    b_row=next(x for x in d['base_design']['profiles'] if x['id']==b)
    ref=next(x for x in d['reference_profiles'] if x['id']==r); ctrl={a['id']:a for a in d['base_design']['controls']}
    checks={a['id']:a for a in d['checks']}; obs=[]
    for e in plan['binding']['schedule'][:prefix]:
        t=e['target']
        if e['kind']=='point': y=int(t in b_row['point_flips'])
        elif e['kind']=='control':y=ctrl[t]['expected'] ^ (t in ref['control_flips']) ^ (t in b_row['control_flips'])
        else:
            a=checks[t];target=a['target']
            exposure=b in a['bias_profiles'] or (hidden and target in b_row['control_flips'])
            y=ctrl[target]['expected'] ^ (target in ref['control_flips']) ^ exposure
        obs.append({'measurement_id':e['id'],'observed':int(y)^int((e['source'],t) in local)})
    return {'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}


def check(args=None,**kwargs):
    args=args or fixture()
    return run(assess,*args,transcript(args,**kwargs))


class ReferenceAuditTests(unittest.TestCase):
    def test_trusted_misattributes_reference(self):
        r=check(fixture('trusted'),r='bad')
        self.assertTrue(r['conditional_bias_required'])
        self.assertFalse(r['conditional_reference_corruption_required'])

    def test_joint_abstains_between_bias_and_reference(self):
        r=check(fixture('joint'),r='bad')
        self.assertEqual(r['compatible_categories'],['bias_only','both','reference_only'])
        self.assertIsNone(r['conditional_unique_category'])
        self.assertFalse(r['conditional_bias_required'])

    def test_shared_mechanism_repeats_confounded_signature(self):
        r=check(fixture('shared'),r='bad')
        self.assertEqual(r['compatible_categories'],['bias_only','both','reference_only'])

    def test_diverse_rejects_bias_only_when_reference_bad(self):
        r=check(r='bad')
        self.assertTrue(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_bias_required'])
        self.assertIn('reference_only',r['compatible_categories'])

    def test_diverse_detects_instrument_bias(self):
        r=check(b='bias')
        self.assertTrue(r['conditional_bias_required'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertEqual(r['conditional_unique_category'],'bias_only')
        self.assertIsNone(r['conditional_unique_pair']) # alias ambiguity

    def test_mixed_effect_cancellation(self):
        joint=check(fixture('joint'),b='bias',r='bad')
        diverse=check(b='bias',r='bad')
        self.assertIn('neither',joint['compatible_categories'])
        self.assertTrue(diverse['conditional_bias_required'])
        self.assertTrue(diverse['conditional_reference_corruption_required'])
        self.assertEqual(diverse['conditional_unique_category'],'both')

    def test_unanchored_bias_remains_possible_in_clean(self):
        r=check()
        self.assertIn('neither',r['compatible_categories'])
        self.assertIn('bias_only',r['compatible_categories'])
        self.assertIsNone(r['conditional_unique_category'])
        self.assertFalse(r['conditional_reference_corruption_required'])

    def test_hidden_dependency_can_misattribute_reference(self):
        r=check(b='bias',hidden=True)
        self.assertTrue(r['conditional_reference_corruption_required'])
        self.assertFalse(r['independence_verified'])
        self.assertFalse(r['source_fault_attributed'])

    def test_local_errors_bounded_separate_from_reference(self):
        r=check(fixture(cap=1,extra=True),local=[('s0','a')])
        self.assertTrue(r['conditional_local_measurement_error_required'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_bias_required'])

    def test_zero_local_error_witness(self):
        r=check(b='bias')
        self.assertTrue(any(z['compatible'] and z['zero_local_errors_possible'] for z in r['pairs']))
        self.assertFalse(r['conditional_local_measurement_error_required'])

    def test_conflict_not_attribution(self):
        r=check(local=[('s0','a')])
        self.assertEqual(r['status'],'no_declared_pair_compatible')
        for k in ('conditional_bias_required','conditional_reference_corruption_required','conditional_local_measurement_error_required'):
            self.assertFalse(r[k])

    def test_prefix_no_terminal_conclusions(self):
        r=check(r='bad',prefix=0)
        self.assertEqual(r['status'],'await_measurements')
        self.assertIsNone(r['conditional_audit_sha256'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertIsNone(r['conditional_unique_category'])
        self.assertIsNotNone(r['next_observation'])

    def test_paired_cost_and_base_event_identity(self):
        plans=[run(prepare,*fixture(m)) for m in ('trusted','joint','shared','diverse')]
        self.assertEqual(plans[0]['total_cost'],plans[1]['total_cost'])
        self.assertEqual(plans[2]['total_cost'],plans[3]['total_cost'])
        self.assertEqual(plans[2]['verification_cost'],1)
        def base(p):return [{k:v for k,v in x.items() if k!='id'} for x in p['binding']['schedule'] if x['kind']!='verification']
        self.assertTrue(all(base(p)==base(plans[0]) for p in plans))

    def test_no_reserved_outcome_or_verification(self):
        r=check()
        self.assertEqual(set(r['conditional_observable_consensus']),{'a','b','c'})
        self.assertNotIn('d',[e['target'] for e in r['plan']['binding']['schedule']])
        self.assertFalse(r['reserved_outcomes_used'])
        for z in r['pairs']:
            self.assertEqual(z['compatible_full_table_count'],2*z['compatible_observable_assignment_count'])

    def test_all_guard_flags_false(self):
        r=check(b='bias',r='bad')
        for key in ('control_truth_verified','independence_verified','error_bounds_verified','model_complete_verified',
                    'source_fault_attributed','stable_target_verified','policy_chronology_verified','reserved_outcomes_used',
                    'observations_acquired','prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted'):
            self.assertIs(r[key],False)

    def test_bad_pins(self):
        a=fixture();t=transcript(a);params=[x for obj in (*a,t) for x in (obj,_digest(obj))]
        for i in (1,3,5,7):
            q=params.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)

    def test_wrong_policy_binding(self):
        t=transcript(fixture('shared'))
        with self.assertRaises(ValueError):run(assess,*fixture('diverse'),t)

    def test_wrong_prefix_ids_and_boolean(self):
        a=fixture()
        for change in ('id','boolean','extra','reorder'):
            t=transcript(a)
            if change=='id':t['observations'][0]['measurement_id']='invalid'
            elif change=='boolean':t['observations'][0]['observed']=True
            elif change=='extra':t['observations'].append(t['observations'][0])
            else:t['observations'].reverse()
            with self.assertRaises(ValueError):run(assess,*a,t)

    def invalid_design(self,change):
        c,d,p=fixture()
        change(d);p['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):run(prepare,c,d,p)

    def test_reserved_reference_rejected(self):
        self.invalid_design(lambda d:d['reference_profiles'][1]['control_flips'].append('d'))

    def test_empty_corruption_rejected(self):
        self.invalid_design(lambda d:d['reference_profiles'][1].update(control_flips=[]))

    def test_duplicate_profile_rejected(self):
        self.invalid_design(lambda d:d['reference_profiles'].append({'id':'alias','control_flips':['ctl1']}))

    def test_unknown_exposure_rejected(self):
        self.invalid_design(lambda d:d['checks'][0].update(bias_profiles=['no_bias']))

    def test_unmatched_cost_rejected(self):
        self.invalid_design(lambda d:d['checks'][0].update(cost=2))

    def test_duplicate_check_rejected(self):
        self.invalid_design(lambda d:d['checks'].append(deepcopy(d['checks'][0])))

    def test_invalid_mechanism_cap_rejected(self):
        self.invalid_design(lambda d:d['mechanisms'][0]['max_errors'].update(discovery=True))

    def test_reference_profile_binding_changes(self):
        c,d,p=fixture();before=run(prepare,c,d,p)['binding_sha256']
        d['reference_profiles'][1]['id']='other';p['design_sha256']=_digest(d)
        self.assertNotEqual(before,run(prepare,c,d,p)['binding_sha256'])

    def test_cli(self):
        a=fixture();t=transcript(a,r='bad')
        with tempfile.TemporaryDirectory() as tmp:
            flags=[]
            for name,obj in zip(('contract','design','policy','transcript'),(*a,t)):
                path=Path(tmp)/(name+'.json');path.write_text(json.dumps(obj))
                flags.extend(['--'+name,str(path),'--'+name+'-sha256',_digest(obj)])
            base=[sys.executable,'-m','athenas_zero']
            p=subprocess.run(base+['prepare-reference-audit']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)['binding_sha256'],t['binding_sha256'])
            cmd=base+['assess-reference-audit']+flags
            z=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(z.returncode,0,z.stderr)
            self.assertEqual(json.loads(z.stdout)['version'],'0.2.36')
            self.assertTrue(json.loads(z.stdout)['conditional_reference_corruption_required'])
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)


if __name__=='__main__':unittest.main()
