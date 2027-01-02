"""E-057 topology separation, conditional requirements, prefix and pin tests."""
from copy import deepcopy
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from athenas_zero.portuguese import _digest
from athenas_zero.dependency_audit import prepare,assess,GUARDS
from test_countermodel_planning import run
from test_reference_audit import fixture as reference_fixture


def fixture(mode='discriminant_optimal',cap=0):
    c,rd,_=reference_fixture('diverse',cap=cap,extra=bool(cap))
    target=next(a['id'] for a in rd['checks'] if a['role']=='diverse')
    others=[a['id'] for a in rd['checks'] if a['role']=='diverse']
    count=3 if cap else 1
    probes=[{'id':role+str(i),'mechanism':'prov','phase':'discovery','role':role,'cost':1}
            for role in ('ordinary','discriminant') for i in range(count)]
    def top(name,adds,marker):
        return {'id':name,'verification_additions':adds,
                'probe_predictions':{p['id']:int(marker and p['role']=='discriminant') for p in probes}}
    d={'schema':1,'kind':'dependency_audit_design','contract_sha256':_digest(c),'reference_design':rd,
       'topologies':[top('nominal',{},False),top('hidden',{p:['alias','bias'] for p in others},True),
                     top('hidden_unanchored',{target:['unanchored']},False)],
       'probe_mechanisms':[{'id':'prov','max_errors':{'discovery':cap,'validation':0}}],
       'probes':probes,'probe_budget':count}
    p={'schema':1,'kind':'dependency_audit_policy','design_sha256':_digest(d),'mode':mode}
    return c,d,p


def transcript(args,top='nominal',b='no_bias',r='valid_reference',marker=None,local=(),prefix=None):
    c,d,p=args;rd=d['reference_design'];plan=run(prepare,*args)
    t=next(x for x in d['topologies'] if x['id']==top)
    mt=next(x for x in d['topologies'] if x['id']==(marker or top))
    b_row=next(x for x in rd['base_design']['profiles'] if x['id']==b)
    ref=next(x for x in rd['reference_profiles'] if x['id']==r)
    ctrl={x['id']:x for x in rd['base_design']['controls']};checks={a['id']:a for a in rd['checks']}
    obs=[]
    for e in plan['binding']['schedule'][:prefix]:
        t_id=e['target']
        if e['kind']=='point':y=int(t_id in b_row['point_flips'])
        elif e['kind']=='control':y=ctrl[t_id]['expected']^(t_id in ref['control_flips'])^(t_id in b_row['control_flips'])
        elif e['kind']=='verification':
            a=checks[t_id];target=a['target'];exposure=b in a['bias_profiles'] or b in t['verification_additions'].get(t_id,())
            y=ctrl[target]['expected']^(target in ref['control_flips'])^exposure
        else:y=mt['probe_predictions'][t_id]
        obs.append({'measurement_id':e['id'],'observed':int(y)^int((e['source'],t_id) in local)})
    return {'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}


def check(args=None,**kwargs):
    args=args or fixture()
    return run(assess,*args,transcript(args,**kwargs))


class DependencyAuditTests(unittest.TestCase):
    def test_prospective_discrimination(self):
        opt=run(prepare,*fixture());ordinary=run(prepare,*fixture('ordinary_fixed'))
        self.assertEqual(opt['selected_probe_ids'],['discriminant0'])
        self.assertEqual(ordinary['selected_probe_ids'],['ordinary0'])
        self.assertEqual(opt['probe_cost'],ordinary['probe_cost'])
        self.assertEqual(opt['nominal_separated_count'],1);self.assertEqual(ordinary['nominal_separated_count'],0)

    def test_robust_distance_three(self):
        a=fixture(cap=1);plan=run(prepare,*a)
        self.assertEqual(plan['selected_probe_ids'],['discriminant0','discriminant1','discriminant2'])
        r=check(a,top='hidden',b='bias',local=[('prov','discriminant0')])
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertEqual(r['conditional_unique_topology'],'hidden')

    def test_overlap_witness(self):
        c,d,p=fixture(cap=1)
        q=run(prepare,c,d,p)
        row=next(x for x in q['pair_diagnostics'] if {x['left'],x['right']}=={'nominal','hidden_unanchored'})
        self.assertFalse(row['separated_under_caps'])
        self.assertEqual(set(row['overlap_response_witness']),set(q['selected_probe_ids']))

    def test_nominal_only_repeats_reference_failure(self):
        r=check(fixture('nominal_only'),top='hidden',b='bias')
        self.assertTrue(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_hidden_dependency_required'])

    def test_open_topologies_prevents_wrong_reference_requirement(self):
        r=check(fixture('open_topologies'),top='hidden',b='bias')
        self.assertIn('hidden',r['compatible_topology_ids'])
        self.assertIn('nominal',r['compatible_topology_ids'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_hidden_dependency_required'])

    def test_discriminant_identifies_dependency(self):
        r=check(top='hidden',b='bias')
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertFalse(r['conditional_bias_required']) # shared exposure still confounds causes
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertEqual(r['conditional_unique_topology'],'hidden')
        self.assertIsNone(r['conditional_unique_category'])
        self.assertIn('reference_only',r['compatible_categories'])
        self.assertIsNone(r['conditional_unique_triple'])

    def test_unanchored_cannot_be_excluded_prospectively(self):
        p=run(prepare,*fixture())
        self.assertEqual(p['nominal_not_separable_even_with_all_probes'],['hidden_unanchored'])
        r=check()
        self.assertIn('nominal',r['compatible_topology_ids'])
        self.assertIn('hidden_unanchored',r['compatible_topology_ids'])
        self.assertIsNone(r['conditional_unique_topology'])
        self.assertFalse(r['conditional_hidden_dependency_required'])

    def test_hidden_even_without_instrument_bias(self):
        r=check(top='hidden')
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertFalse(r['conditional_bias_required'])

    def test_bad_marker_can_hide_dependency(self):
        r=check(top='hidden',b='bias',marker='nominal')
        self.assertNotIn('hidden',r['compatible_topology_ids'])
        self.assertTrue(r['conditional_reference_corruption_required'])
        self.assertFalse(r['provenance_truth_verified'])

    def test_bad_marker_can_make_false_dependency_required(self):
        r=check(marker='hidden')
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertFalse(r['independence_verified'])

    def test_local_provenance_error_required_when_marker_differs_within_cap(self):
        r=check(fixture(cap=1),top='hidden',b='bias',local=[('prov','discriminant0')])
        self.assertTrue(r['conditional_local_measurement_error_required'])
        self.assertTrue(all(not p['zero_local_errors_possible'] for t in r['topologies'] for p in t['compatible_pairs']))

    def test_conflict_does_not_attribute(self):
        r=check(local=[('s0','a')])
        self.assertEqual(r['status'],'no_declared_triple_compatible')
        self.assertIsNone(r['conditional_unique_topology'])
        for k in ('conditional_hidden_dependency_required','conditional_bias_required','conditional_reference_corruption_required',
                  'conditional_local_measurement_error_required'):self.assertFalse(r[k])

    def test_prefix_no_certificate(self):
        r=check(top='hidden',b='bias',prefix=0)
        self.assertEqual(r['status'],'await_measurements')
        self.assertIsNone(r['conditional_audit_sha256'])
        self.assertFalse(r['conditional_hidden_dependency_required'])
        self.assertIsNone(r['conditional_unique_topology'])
        self.assertIsNotNone(r['next_observation'])

    def test_no_reserved_use(self):
        r=check(top='hidden',b='bias')
        self.assertEqual(set(r['conditional_observable_consensus']),{'a','b','c'})
        self.assertNotIn('d',[e['target'] for e in r['plan']['binding']['schedule']])
        for t in r['topologies']:
            for q in t['compatible_pairs']:self.assertEqual(q['compatible_full_table_count'],2*q['compatible_observable_assignment_count'])
        self.assertFalse(r['reserved_outcomes_used'])

    def test_all_guard_flags_false(self):
        r=check(top='hidden')
        for k in GUARDS:self.assertIs(r[k],False)

    def test_schedule_equal_except_probes(self):
        plans=[run(prepare,*fixture(m)) for m in ('nominal_only','open_topologies','ordinary_fixed','discriminant_optimal')]
        self.assertEqual(plans[0]['total_cost'],plans[1]['total_cost'])
        self.assertEqual(plans[2]['total_cost'],plans[3]['total_cost'])
        def base(p):return [{k:v for k,v in e.items() if k!='id'} for e in p['binding']['schedule'] if e['kind']!='provenance']
        self.assertTrue(all(base(p)==base(plans[0]) for p in plans))

    def test_wrong_pins_and_policy(self):
        a=fixture();t=transcript(a);params=[x for obj in (*a,t) for x in (obj,_digest(obj))]
        for i in (1,3,5,7):
            q=params.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)
        with self.assertRaises(ValueError):run(assess,*fixture('ordinary_fixed'),t)

    def test_prefix_tampering(self):
        a=fixture()
        for kind in ('boolean','extra','reorder','id'):
            t=transcript(a)
            if kind=='boolean':t['observations'][0]['observed']=True
            elif kind=='extra':t['observations'].append(t['observations'][0])
            elif kind=='reorder':t['observations'].reverse()
            else:t['observations'][0]['measurement_id']='invalid'
            with self.assertRaises(ValueError):run(assess,*a,t)

    def invalid(self,change):
        c,d,p=fixture();change(d);p['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):run(prepare,c,d,p)

    def test_unknown_probe_group(self):
        self.invalid(lambda d:d['probes'][0].update(mechanism='unknown'))

    def test_reserved_probe_id(self):
        self.invalid(lambda d:d['probes'][0].update(id='d'))

    def test_over_budget(self):
        self.invalid(lambda d:d.update(probe_budget=0))

    def test_bad_topology_signature(self):
        self.invalid(lambda d:d['topologies'][0]['probe_predictions'].update(ordinary0=True))

    def test_nominal_exposure_not_permitted(self):
        self.invalid(lambda d:d['topologies'][0].update(verification_additions={'diverse_ctl1':['bias']}))

    def test_unknown_exposure(self):
        self.invalid(lambda d:d['topologies'][1].update(verification_additions={'diverse_ctl1':['no_bias']}))

    def test_no_shared_check_override(self):
        self.invalid(lambda d:d['topologies'][1].update(verification_additions={'shared_ctl1':['bias']}))

    def test_group_cannot_reuse_source(self):
        self.invalid(lambda d:d['probe_mechanisms'][0].update(id='s0'))

    def test_duplicate_topology(self):
        def duplicate(d):
            copy=deepcopy(d['topologies'][1]);copy['id']='duplicate';d['topologies'].append(copy)
        self.invalid(duplicate)

    def test_cli(self):
        a=fixture();t=transcript(a,top='hidden',b='bias')
        with tempfile.TemporaryDirectory() as tmp:
            flags=[]
            for name,obj in zip(('contract','design','policy','transcript'),(*a,t)):
                path=Path(tmp)/(name+'.json');path.write_text(json.dumps(obj))
                flags.extend(['--'+name,str(path),'--'+name+'-sha256',_digest(obj)])
            base=[sys.executable,'-m','athenas_zero']
            p=subprocess.run(base+['prepare-dependency-audit']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(json.loads(p.stdout)['binding_sha256'],t['binding_sha256'])
            cmd=base+['assess-dependency-audit']+flags
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)['version'],'0.2.39')
            self.assertTrue(json.loads(r.stdout)['conditional_hidden_dependency_required'])
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)


if __name__=='__main__':unittest.main()
