"""E-055 prospective discriminant selection, robust response overlap and replay."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from athenas_zero.shared_bias_controls import prepare,assess
from athenas_zero.portuguese import _digest
from test_countermodel_planning import fixture,run


def design(c,cap=0,budget=1,extra=False):
    controls=[{'id':'ctl0','source':'s0','phase':'discovery','expected':0,'cost':1,'role':'ordinary'},
              {'id':'ctl1','source':'s0','phase':'discovery','expected':1,'cost':1,'role':'discriminant'}]
    if extra:
        controls.extend({'id':f'ctl{i}','source':'s0','phase':'discovery','expected':i%2,'cost':1,'role':'discriminant'} for i in (2,3))
    effects=[r['id'] for r in controls if r['role']=='discriminant']
    profiles=[{'id':'no_bias','point_flips':[],'control_flips':[]},
              {'id':'bias','point_flips':['a'],'control_flips':effects},
              {'id':'alias','point_flips':['b'],'control_flips':effects},
              {'id':'unanchored','point_flips':['c'],'control_flips':[]}]
    return {'schema':1,'kind':'shared_bias_control_design','contract_sha256':_digest(c),
            'sources':[{'id':s,'max_errors':{'discovery':cap,'validation':0},'point_cost':1} for s in ('s0','s1')],
            'controls':controls,'profiles':profiles,'control_budget':budget}


def example(mode='discriminant_optimal',**kwargs):
    c,_,_=fixture();d=design(c,**kwargs)
    p={'schema':1,'kind':'shared_bias_control_policy','design_sha256':_digest(d),'mode':mode}
    return c,d,p


def transcript(args,profile='no_bias',flip_events=(),prefix=None):
    c,d,p=args;plan=run(prepare,*args);row=next(x for x in d['profiles'] if x['id']==profile)
    ctr={x['id']:x['expected'] for x in d['controls']}
    t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':[]}
    for m in plan['binding']['schedule'][:prefix]:
        y=(int(m['target'] in row['point_flips']) if m['kind']=='point' else ctr[m['target']]^int(m['target'] in row['control_flips']))
        t['observations'].append({'measurement_id':m['id'],'observed':y^int((m['source'],m['target']) in flip_events)})
    return t


def check(args,**kwargs):return run(assess,*args,transcript(args,**kwargs))


class SharedBiasTests(unittest.TestCase):
    def test_optimal_control_better_than_ordinary_same_cost(self):
        a=run(prepare,*example());b=run(prepare,*example(mode='ordinary_fixed'))
        self.assertEqual(a['selected_control_ids'],['ctl1']);self.assertEqual(b['selected_control_ids'],['ctl0'])
        self.assertEqual(a['null_separated_profiles'],['alias','bias']);self.assertEqual(b['null_separated_profiles'],[])
        self.assertEqual(a['control_cost'],b['control_cost'])

    def test_alias_not_uniquely_identified(self):
        r=check(example(),profile='bias')
        self.assertTrue(r['conditional_bias_required']);self.assertEqual(r['compatible_profile_ids'],['alias','bias'])
        self.assertIsNone(r['conditional_unique_profile']);self.assertIsNone(r['conditional_observable_consensus']['a'])
        self.assertIsNone(r['conditional_observable_consensus']['b'])
        self.assertIsNotNone(r['conditional_bias_requirement_sha256'])

    def test_unanchored_bias_cannot_be_distinguished(self):
        args=example();r=check(args,profile='unanchored')
        self.assertFalse(r['conditional_bias_required']);self.assertIn('no_bias',r['compatible_profile_ids'])
        self.assertIn('unanchored',r['plan']['null_not_separable_even_with_all_controls'])

    def test_no_alert_for_no_bias(self):
        r=check(example());self.assertTrue(r['null_compatible'])
        self.assertFalse(r['conditional_bias_required']);self.assertIsNone(r['conditional_bias_requirement_sha256'])

    def test_invalid_reference_can_mimic_bias(self):
        r=check(example(),flip_events=[('s0','ctl1')])
        self.assertTrue(r['conditional_bias_required'])
        self.assertFalse(r['control_truth_verified']);self.assertFalse(r['source_fault_attributed'])
        self.assertFalse(r['scientific_acceptance'])

    def test_outside_model_is_not_bias_required(self):
        r=check(example(),flip_events=[('s0','a')])
        self.assertEqual(r['status'],'no_declared_profile_compatible')
        self.assertEqual(r['compatible_profile_ids'],[])
        self.assertFalse(r['conditional_bias_required'])
        self.assertTrue(r['provisional_null_excluded'])

    def test_distance_three_separates_with_cap_one(self):
        a=run(prepare,*example(cap=1,budget=3,extra=True))
        self.assertEqual(a['selected_control_ids'],['ctl1','ctl2','ctl3'])
        self.assertEqual(a['null_separated_profiles'],['alias','bias'])
        self.assertEqual(a['control_cost'],3)
        for events in ([],[('s0','ctl1')],[('s0','ctl2')],[('s0','ctl3')],[('s0','a')]):
            r=check(example(cap=1,budget=3,extra=True),profile='bias',flip_events=events)
            self.assertTrue(r['conditional_bias_required'])

    def test_distance_two_not_separated_at_cap_one(self):
        p=run(prepare,*example(cap=1,budget=2,extra=True))
        self.assertEqual(p['null_separated_profiles'],[])
        self.assertEqual(p['selected_control_ids'],[])
        self.assertEqual(p['control_cost'],0)

    def test_overlap_witness_uses_separate_lane_caps(self):
        c,d,p=example(cap=1,budget=3,extra=True,mode='ordinary_fixed')
        for ctrl in d['controls']:ctrl['role']='ordinary'
        d['controls'][0]['role']='discriminant'
        p['design_sha256']=_digest(d);r=run(prepare,c,d,p)
        pair=next(x for x in r['pair_diagnostics'] if {x['left'],x['right']}=={'no_bias','bias'})
        self.assertTrue(pair['separated_under_caps']);self.assertIsNone(pair['overlap_response_witness'])
        d['controls'][3]['source']='s1';p['design_sha256']=_digest(d);r=run(prepare,c,d,p)
        pair=next(x for x in r['pair_diagnostics'] if {x['left'],x['right']}=={'no_bias','bias'})
        self.assertFalse(pair['separated_under_caps']);self.assertIsNotNone(pair['overlap_response_witness'])

    def test_zero_spend_when_no_control_improves_model_separation(self):
        c,d,p=example()
        for profile in d['profiles']:profile['control_flips']=[]
        p['design_sha256']=_digest(d);r=run(prepare,c,d,p)
        self.assertEqual(r['selected_control_ids'],[]);self.assertEqual(r['null_separated_count'],0)

    def test_tie_uses_cheapest_and_deterministic_id(self):
        c,d,p=example(budget=3,extra=True)
        d['controls'][1]['cost']=2
        p['design_sha256']=_digest(d);r=run(prepare,c,d,p)
        self.assertEqual(r['selected_control_ids'],['ctl2'])

    def test_prefix_does_not_certify_provisional_result(self):
        args=example();r=check(args,profile='bias',prefix=3)
        self.assertFalse(r['complete']);self.assertEqual(r['status'],'await_measurements')
        self.assertIsNone(r['conditional_bias_requirement_sha256']);self.assertFalse(r['conditional_bias_required'])
        self.assertIsNone(r['conditional_unique_profile'])

    def test_no_reserved_values_in_witness(self):
        r=check(example(),profile='bias')
        self.assertNotIn('d',r['conditional_observable_consensus'])
        for row in r['profiles']:
            if row['compatible']:
                self.assertNotIn('d',row['observable_truth_witness'])
                self.assertEqual(row['compatible_full_table_count'],2*row['compatible_observable_assignment_count'])

    def test_two_observable_points_bit_masks(self):
        c,_,_=fixture();c['points'][2]['role']='reserved';d=design(c)
        d['profiles']=[x for x in d['profiles'] if x['id']!='unanchored']
        p={'schema':1,'kind':'shared_bias_control_policy','design_sha256':_digest(d),'mode':'discriminant_optimal'}
        r=check((c,d,p),profile='bias')
        self.assertTrue(r['conditional_bias_required'])
        for row in r['profiles']:
            if row['compatible']:self.assertEqual(row['compatible_full_table_count'],4)

    def test_conflict_certificate_extra_pins(self):
        args=example();t=transcript(args,profile='bias');r=run(assess,*args,t)
        pins={k:r[k] for k in ('contract_sha256','design_sha256','policy_sha256','binding_sha256','transcript_sha256')}
        self.assertEqual(r['conditional_bias_requirement_sha256'],_digest({'schema':1,'kind':'declared_shared_bias_requirement',
                                                                           **pins,'compatible_profiles':r['profiles']}))

    def test_malformed_design_rejected(self):
        for kind in ('reserve','control_unknown','null_flip','duplicate','missing_null','bool','unaffordable','control_id','wrong_source','future'):
            c,d,p=example()
            if kind=='reserve':d['profiles'][1]['point_flips']=['d']
            elif kind=='control_unknown':d['profiles'][1]['control_flips']=['unknown']
            elif kind=='null_flip':d['profiles'][0]['point_flips']=['a']
            elif kind=='duplicate':d['profiles'][2]['point_flips']=['a']
            elif kind=='missing_null':d['profiles'].pop(0)
            elif kind=='bool':d['controls'][0]['expected']=True
            elif kind=='unaffordable':d['control_budget']=0
            elif kind=='control_id':d['controls'][0]['id']='a'
            elif kind=='wrong_source':d['controls'][0]['source']='unknown'
            else:d['future_outcomes']={'a':1}
            p['design_sha256']=_digest(d)
            with self.subTest(kind=kind),self.assertRaises(ValueError):run(prepare,c,d,p)

    def test_invalid_policy_rejected(self):
        for key,val in [('schema',True),('mode','free'),('design_sha256','0'*64),('future',{'a':1})]:
            c,d,p=example();p[key]=val
            with self.assertRaises(ValueError):run(prepare,c,d,p)

    def test_incompatible_binding_rejected(self):
        a=example();b=example(mode='ordinary_fixed')
        with self.assertRaises(ValueError):run(assess,*b,transcript(a))
        c,d,p=a;t=transcript(a);d['controls'][1]['expected']=0;p['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):run(assess,c,d,p,t)

    def test_wrong_transcript_data_rejected(self):
        for kind in ('order','duplicate','bool','extra','nonbinary','long','reserve'):
            a=example();t=transcript(a)
            if kind=='order':t['observations'][0],t['observations'][1]=t['observations'][1],t['observations'][0]
            elif kind=='duplicate':t['observations'][1]=t['observations'][0]
            elif kind=='bool':t['observations'][0]['observed']=True
            elif kind=='extra':t['observations'][0]['source']='s0'
            elif kind=='nonbinary':t['observations'][0]['observed']=2
            elif kind=='long':t['observations'].append(t['observations'][0])
            else:t['reserved_outcomes']={'d':1}
            with self.subTest(kind=kind),self.assertRaises(ValueError):run(assess,*a,t)

    def test_replay_deterministic_nonmutating_and_no_promotion(self):
        a=example();t=transcript(a,profile='bias');before=deepcopy((a,t));r=run(assess,*a,t)
        self.assertEqual((a,t),before);self.assertEqual(r,run(assess,*a,t))
        for k in ('source_fault_attributed','source_independence_verified','control_truth_verified','bias_model_complete_verified',
                  'stable_target_verified','error_bounds_verified','policy_chronology_verified','reserved_outcomes_used','observations_acquired',
                  'prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted'):
            self.assertIs(r[k],False)

    def test_bad_pins_rejected(self):
        a=example();t=transcript(a);args=[x for o in (*a,t) for x in (o,_digest(o))]
        for i in (1,3,5,7):
            q=args.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)

    def test_cli_prepare_assess(self):
        a=example();t=transcript(a,profile='bias')
        with tempfile.TemporaryDirectory() as directory:
            flags=[]
            for name,obj in zip(('contract','design','policy','transcript'),(*a,t)):
                path=Path(directory)/(name+'.json');path.write_text(json.dumps(obj));flags.extend(['--'+name,str(path),'--'+name+'-sha256',_digest(obj)])
            base=[sys.executable,'-m','athenas_zero']
            r=subprocess.run(base+['prepare-shared-bias-controls']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['binding_sha256'],t['binding_sha256'])
            cmd=base+['assess-shared-bias-controls']+flags;z=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(json.loads(z.stdout)['version'],'0.2.39')
            self.assertTrue(json.loads(z.stdout)['conditional_bias_required'])
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
