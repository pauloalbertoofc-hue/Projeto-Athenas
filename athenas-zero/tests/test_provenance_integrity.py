"""E-058 joint channel/topology hypotheses, exact frontier and adversarial replays."""
from copy import deepcopy
from pathlib import Path
import json,subprocess,sys,tempfile,unittest
from athenas_zero.portuguese import _digest
from athenas_zero.provenance_integrity import prepare,assess,GUARDS
from test_countermodel_planning import run
from test_dependency_audit import fixture as dep_fixture


def fixture(mode='contrast_optimal',cap=0,budget=None):
    c,dd,_=dep_fixture(cap=cap);count=3 if cap else 1
    selected=[f'discriminant{i}' for i in range(count)]
    contrasts=[{'id':f'repeat{i}','target':p,'kind':'replicate','expected':None,'mechanism':'audit',
                'phase':'discovery','role':'ordinary','cost':1} for i,p in enumerate(selected)]
    contrasts += [{'id':f'challenge{i}','target':p,'kind':'challenge','expected':i%2,'mechanism':'audit',
                   'phase':'discovery','role':'discriminant','cost':1} for i,p in enumerate(selected)]
    d={'schema':1,'kind':'provenance_integrity_design','contract_sha256':_digest(c),'dependency_design':dd,
       'channel_profiles':[{'id':'intact','marker_flips':[],'contrast_flips':[]},
                           {'id':'flip','marker_flips':selected,'contrast_flips':sorted(a['id'] for a in contrasts)},
                           {'id':'covert','marker_flips':selected,'contrast_flips':sorted(a['id'] for a in contrasts if a['role']=='ordinary')}],
       'contrast_mechanisms':[{'id':'audit','max_errors':{'discovery':cap,'validation':0}}],
       'contrasts':contrasts,'contrast_budget':count if budget is None else budget}
    p={'schema':1,'kind':'provenance_integrity_policy','design_sha256':_digest(d),'mode':mode}
    return c,d,p


def transcript(args,top='nominal',channel='intact',b='no_bias',r='valid_reference',contrast_top=None,contrast_channel=None,
               local=(),prefix=None):
    c,d,p=args;dd=d['dependency_design'];rd=dd['reference_design'];plan=run(prepare,*args)
    tops={x['id']:x for x in dd['topologies']};chans={x['id']:x for x in d['channel_profiles']}
    t=tops[top];ch=chans[channel];ct=tops[contrast_top or top];cc=chans[contrast_channel or channel]
    b_row=next(x for x in rd['base_design']['profiles'] if x['id']==b)
    ref=next(x for x in rd['reference_profiles'] if x['id']==r);ctrl={x['id']:x for x in rd['base_design']['controls']}
    checks={x['id']:x for x in rd['checks']};contrasts={a['id']:a for a in d['contrasts']};obs=[]
    for e in plan['binding']['schedule'][:prefix]:
        x=e['target'];kind=e['kind']
        if kind=='point':y=int(x in b_row['point_flips'])
        elif kind=='control':y=ctrl[x]['expected']^(x in ref['control_flips'])^(x in b_row['control_flips'])
        elif kind=='verification':
            a=checks[x];target=a['target']
            y=ctrl[target]['expected']^(target in ref['control_flips'])^(b in a['bias_profiles'] or b in t['verification_additions'].get(x,()))
        elif kind=='provenance':y=t['probe_predictions'][x]^(x in ch['marker_flips'])
        else:
            a=contrasts[x]
            y=(a['expected'] if a['kind']=='challenge' else ct['probe_predictions'][a['target']])^(x in cc['contrast_flips'])
        obs.append({'measurement_id':e['id'],'observed':int(y)^int((e['source'],x) in local)})
    return {'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}


def check(args=None,**kw):
    args=args or fixture()
    return run(assess,*args,transcript(args,**kw))


class ProvenanceIntegrityTests(unittest.TestCase):
    def test_prospective_frontier_and_ordinary(self):
        opt=run(prepare,*fixture());ordinary=run(prepare,*fixture('ordinary_fixed'))
        self.assertEqual(opt['selected_contrast_ids'],['challenge0'])
        self.assertEqual(ordinary['selected_contrast_ids'],['repeat0'])
        self.assertGreater(opt['critical_pairs_separated'],ordinary['critical_pairs_separated'])
        self.assertEqual(opt['contrast_cost'],ordinary['contrast_cost'])
        self.assertEqual([p['contrast_cost'] for p in opt['frontier']],[0,1])
        self.assertEqual(opt['frontier'][-1]['critical_pairs_separated'],opt['critical_pairs_separated'])

    def test_three_challenges_required_under_one_error(self):
        a=fixture(cap=1);p=run(prepare,*a)
        self.assertEqual(p['selected_contrast_ids'],['challenge0','challenge1','challenge2'])
        r=check(a,top='hidden',channel='flip',b='bias',local=[('audit','challenge0')])
        self.assertTrue(r['conditional_channel_compromise_required'])
        self.assertEqual(r['conditional_unique_channel'],'flip')
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertTrue(r['conditional_local_measurement_error_required'])

    def test_no_waste_beyond_frontier(self):
        a=fixture(budget=2);p=run(prepare,*a)
        self.assertEqual(p['contrast_cost'],1)
        self.assertEqual(p['frontier'][-1]['contrast_cost'],1)

    def test_trusted_markers_repeat_false_reference_requirement(self):
        r=check(fixture('trusted_markers'),top='hidden',channel='flip',b='bias')
        self.assertTrue(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_hidden_dependency_required'])

    def test_open_channels_preserve_true_alternative(self):
        r=check(fixture('open_channels'),top='hidden',channel='flip',b='bias')
        self.assertIn(['hidden','flip'],r['compatible_joint_states'])
        self.assertIn(['nominal','intact'],r['compatible_joint_states'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertFalse(r['conditional_channel_compromise_required'])

    def test_repetition_not_enough(self):
        r=check(fixture('ordinary_fixed'),top='hidden',channel='flip',b='bias')
        self.assertIn(['hidden','flip'],r['compatible_joint_states'])
        self.assertIn(['nominal','intact'],r['compatible_joint_states'])
        self.assertFalse(r['conditional_channel_compromise_required'])

    def test_contrast_identifies_hidden_compromised_topology(self):
        r=check(top='hidden',channel='flip',b='bias')
        self.assertTrue(r['conditional_channel_compromise_required'])
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertEqual(r['conditional_unique_joint_state'],['hidden','flip'])
        self.assertFalse(r['conditional_reference_corruption_required'])
        self.assertIsNone(r['conditional_unique_category']) # cause trade-off still present

    def test_false_dependent_marker_recovered(self):
        r=check(top='nominal',channel='flip',r='bad')
        self.assertTrue(r['conditional_channel_compromise_required'])
        self.assertFalse(r['conditional_hidden_dependency_required'])
        self.assertIn(['nominal','flip'],r['compatible_joint_states'])

    def test_covert_channel_still_indistinguishable(self):
        r=check(top='hidden',channel='covert',b='bias')
        self.assertIn(['hidden','covert'],r['compatible_joint_states'])
        self.assertIn(['nominal','intact'],r['compatible_joint_states'])
        self.assertFalse(r['conditional_channel_compromise_required'])

    def test_overlap_witness_includes_base_markers_and_contrast(self):
        plan=run(prepare,*fixture())
        w=next(r['common_response'] for r in plan['unseparated_critical_pair_witnesses']
               if {tuple(r['left']),tuple(r['right'])}=={('hidden','covert'),('nominal','intact')})
        self.assertEqual(set(w),{'discriminant0','challenge0'})

    def test_forged_contrast_causes_false_compromise(self):
        r=check(top='nominal',r='bad',contrast_top='hidden',contrast_channel='flip')
        self.assertTrue(r['conditional_channel_compromise_required'])
        self.assertTrue(r['conditional_hidden_dependency_required'])
        self.assertFalse(r['contrast_reference_verified'])

    def test_masked_contrast_blocks_compromise_identification(self):
        r=check(top='hidden',channel='flip',b='bias',contrast_top='nominal',contrast_channel='intact')
        self.assertFalse(r['conditional_channel_compromise_required'])
        self.assertNotIn(['hidden','flip'],r['compatible_joint_states'])
        self.assertFalse(r['channel_integrity_verified'])

    def test_prefix_never_terminal(self):
        r=check(top='hidden',channel='flip',b='bias',prefix=0)
        self.assertEqual(r['status'],'await_measurements')
        self.assertFalse(r['conditional_channel_compromise_required'])
        self.assertIsNone(r['conditional_unique_joint_state'])
        self.assertIsNone(r['conditional_audit_sha256'])
        self.assertIsNotNone(r['next_observation'])

    def test_total_conflict_not_causal_attribution(self):
        r=check(local=[('s0','a')])
        self.assertEqual(r['status'],'no_declared_quadruple_compatible')
        for k in ('conditional_channel_compromise_required','conditional_hidden_dependency_required','conditional_bias_required',
                  'conditional_reference_corruption_required','conditional_local_measurement_error_required'):self.assertFalse(r[k])

    def test_reserve_never_measured(self):
        r=check()
        self.assertNotIn('d',[e['target'] for e in r['plan']['binding']['schedule']])
        self.assertEqual(set(r['conditional_observable_consensus']),{'a','b','c'})
        for s in r['states']:
            for p in s['compatible_pairs']:self.assertEqual(p['compatible_full_table_count'],2*p['compatible_observable_assignment_count'])

    def test_all_guards_false(self):
        for k in GUARDS:self.assertIs(check(top='hidden',channel='flip')[k],False)

    def test_base_schedule_same(self):
        plans=[run(prepare,*fixture(m)) for m in ('trusted_markers','open_channels','ordinary_fixed','contrast_optimal')]
        def base(p):return [{k:v for k,v in e.items() if k!='id'} for e in p['binding']['schedule'] if e['kind']!='contrast']
        self.assertTrue(all(base(p)==base(plans[0]) for p in plans))

    def test_wrong_pins_and_transcript_binding(self):
        a=fixture();t=transcript(a);params=[x for obj in (*a,t) for x in (obj,_digest(obj))]
        for i in (1,3,5,7):
            q=params.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)
        with self.assertRaises(ValueError):run(assess,*fixture('ordinary_fixed'),t)

    def test_tampered_order_and_data(self):
        a=fixture()
        for kind in ('boolean','extra','id','reorder'):
            t=transcript(a)
            if kind=='boolean':t['observations'][0]['observed']=True
            elif kind=='extra':t['observations'].append(t['observations'][0])
            elif kind=='id':t['observations'][0]['measurement_id']='wrong'
            else:t['observations'].reverse()
            with self.assertRaises(ValueError):run(assess,*a,t)

    def invalid(self,change):
        c,d,p=fixture();change(d);p['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):run(prepare,c,d,p)

    def test_intact_not_allowed_flips(self):
        self.invalid(lambda d:d['channel_profiles'][0].update(marker_flips=['discriminant0']))

    def test_duplicate_channel_signature(self):
        def add(d):
            z=deepcopy(d['channel_profiles'][1]);z['id']='alias';d['channel_profiles'].append(z)
        self.invalid(add)

    def test_unknown_probe_flip(self):
        self.invalid(lambda d:d['channel_profiles'][1].update(marker_flips=['unknown']))

    def test_unselected_contrast_target(self):
        self.invalid(lambda d:d['contrasts'][0].update(target='ordinary0'))

    def test_challenge_requires_binary_reference(self):
        self.invalid(lambda d:d['contrasts'][1].update(expected=True))

    def test_replicate_requires_no_reference(self):
        self.invalid(lambda d:d['contrasts'][0].update(expected=0))

    def test_mismatched_phase(self):
        self.invalid(lambda d:d['contrasts'][0].update(phase='validation'))

    def test_shared_group_ids_rejected(self):
        self.invalid(lambda d:d['contrast_mechanisms'][0].update(id='prov'))

    def test_budget_rejects_unaffordable_baseline(self):
        self.invalid(lambda d:d.update(contrast_budget=0))

    def test_reserved_id_rejected(self):
        self.invalid(lambda d:d['contrasts'][0].update(id='d'))

    def test_cli(self):
        a=fixture();t=transcript(a,top='hidden',channel='flip',b='bias')
        with tempfile.TemporaryDirectory() as tmp:
            flags=[]
            for name,obj in zip(('contract','design','policy','transcript'),(*a,t)):
                path=Path(tmp)/(name+'.json');path.write_text(json.dumps(obj))
                flags.extend(['--'+name,str(path),'--'+name+'-sha256',_digest(obj)])
            base=[sys.executable,'-m','athenas_zero']
            p=subprocess.run(base+['prepare-provenance-integrity']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(json.loads(p.stdout)['binding_sha256'],t['binding_sha256'])
            cmd=base+['assess-provenance-integrity']+flags
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['version'],'0.2.41')
            self.assertTrue(json.loads(r.stdout)['conditional_channel_compromise_required'])
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)


if __name__=='__main__':unittest.main()
