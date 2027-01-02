"""E-059 finite fault envelope, conditional margins and fail-closed behavior."""
from copy import deepcopy
from pathlib import Path
import json, subprocess, sys, tempfile, unittest
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_certification import prepare, assess, GUARDS, _minimum_failure
from athenas_zero.provenance_integrity import prepare as old_prepare, assess as old_assess
from test_provenance_integrity import fixture as prior_fixture, transcript as prior_transcript
from test_countermodel_planning import run


def fixture(cap=0, budget=2):
    c,d,p=prior_fixture(cap=cap);old=run(old_prepare,c,d,p)
    targets={k:sorted(e['target'] for e in old['binding']['schedule'] if e['kind']==k) for k in ('provenance','contrast')}
    env={'schema':1,'kind':'adversarial_premise_envelope','integrity_binding_sha256':old['binding_sha256'],
         'groups':[{'id':'marker','targets':targets['provenance'],'cost':1},
                   {'id':'contrast','targets':targets['contrast'],'cost':1}],
         'max_budget':budget}
    return c,d,p,env


def transcript(a, **kw):
    t=prior_transcript(a[:3],**kw);t['binding_sha256']=run(prepare,*a)['binding_sha256'];return t


def check(a=None, **kw):
    a=a or fixture();return run(assess,*a,transcript(a,**kw))


class AdversarialCertificationTests(unittest.TestCase):
    def test_fixed_acquisition(self):
        a=fixture();p=run(prepare,*a);old=run(old_prepare,*a[:3])
        self.assertEqual(p['binding']['schedule'],old['binding']['schedule'])
        self.assertEqual(p['total_experimental_cost'],old['total_cost'])
        self.assertEqual(p['failure_subset_count'],4)

    def test_zero_budget_matches_old(self):
        a=fixture();t=transcript(a,top='hidden',channel='flip',b='bias')
        r=run(assess,*a,t);old=run(old_assess,*a[:3],prior_transcript(a[:3],top='hidden',channel='flip',b='bias'))
        self.assertTrue(old['conditional_channel_compromise_required'])
        self.assertEqual(r['budget_frontier'][0]['properties']['channel_compromise'],'certified_true')
        self.assertEqual(r['budget_frontier'][0]['properties']['hidden_dependency'],'certified_true')

    def test_single_failure_contests_commitment(self):
        r=check(top='hidden',channel='flip',b='bias')
        self.assertEqual(r['budget_frontier'][1]['properties']['channel_compromise'],'ambiguous')
        w=next(x for x in r['property_minimum_witnesses'] if x['property']=='channel_compromise')
        self.assertEqual(w['minimum_false']['cost'],1)
        self.assertEqual(w['minimum_true']['cost'],0)

    def test_positive_certificate_for_absence(self):
        r=check(top='nominal',channel='flip')
        self.assertEqual(r['budget_frontier'][0]['properties']['reference_corruption'],'certified_false')

    def test_forgeries_admit_countermodel(self):
        r=check(contrast_top='hidden',contrast_channel='flip')
        self.assertEqual(r['budget_frontier'][0]['properties']['channel_compromise'],'certified_true')
        self.assertEqual(r['budget_frontier'][1]['properties']['channel_compromise'],'ambiguous')

    def test_fault_minima_all_catalog_beyond_ceiling(self):
        a=fixture(budget=0);r=check(a,top='hidden',channel='flip',b='bias')
        w=next(x for x in r['property_minimum_witnesses'] if x['property']=='channel_compromise')
        self.assertEqual(w['minimum_false']['cost'],1)
        self.assertEqual(len(r['budget_frontier']),1)

    def test_compatible_counts_monotone(self):
        r=check(top='hidden',channel='flip',b='bias')
        counts=[x['compatible_quadruple_count'] for x in r['budget_frontier']]
        self.assertEqual(counts,sorted(counts));self.assertGreater(counts[-1],counts[0])

    def test_exact_minimum_two_groups(self):
        lanes={('discovery','s'):0,('validation','s'):0}
        mismatch={('discovery','s'):{'a'},('validation','s'):{'b'}}
        subsets=[(0,(),frozenset()),(1,('a',),frozenset('a')),(1,('b',),frozenset('b')),(2,('a','b'),frozenset('ab'))]
        r=_minimum_failure(mismatch,lanes,subsets);self.assertEqual(r['cost'],2);self.assertEqual(r['failed_group_ids'],['a','b'])

    def test_overlap_not_double_counted(self):
        lanes={('discovery','s'):0};mismatch={('discovery','s'):{'a','b'}}
        subsets=[(0,(),frozenset()),(1,('x',),frozenset('a')),(1,('y',),frozenset('a')),
                 (2,('x','y'),frozenset('a'))]
        self.assertIsNone(_minimum_failure(mismatch,lanes,subsets))

    def test_residual_local_quota(self):
        lane=('discovery','s');mismatch={lane:{'a','b'}}
        subsets=[(0,(),frozenset()),(2,('x',),frozenset('a'))]
        r=_minimum_failure(mismatch,{lane:1},subsets)
        self.assertEqual(r['cost'],2);self.assertEqual(r['residual_discrepancies'][0]['targets'],['b'])

    def test_lexicographic_witness(self):
        caps={('discovery','s'):0};m={('discovery','s'):{'a'}}
        subsets=[(0,(),frozenset()),(1,('a',),frozenset('a')),(1,('z',),frozenset('a'))]
        self.assertEqual(_minimum_failure(m,caps,subsets)['failed_group_ids'],['a'])

    def test_uncovered_target_reported(self):
        a=fixture();a[3]['groups'].pop();a[3]['max_budget']=1
        p=run(prepare,*a);self.assertEqual(p['uncovered_marker_contrast_targets'],['challenge0'])

    def test_prefix_no_certification_or_digest(self):
        for k in (0,1,4):
            r=check(prefix=k);self.assertFalse(r['complete']);self.assertEqual(r['status'],'await_measurements')
            self.assertIsNone(r['terminal_certification_sha256']);self.assertIsNotNone(r['next_observation'])
            for f in r['budget_frontier']:
                self.assertEqual(set(f['properties'].values()),{'await_measurements'})
                self.assertTrue(all(v is None for v in f['conditional_observable_consensus'].values()))

    def test_no_vacuous_certificate(self):
        a=fixture();t=transcript(a)
        plan=run(prepare,*a)
        # Contradict two point readings of the same target with no local errors.
        pts={}
        for i,e in enumerate(plan['binding']['schedule']):
            if e['kind']=='point':
                if e['target'] in pts:t['observations'][i]['observed']^=1;break
                pts[e['target']]=i
        else:self.fail('fixture must contain repeated point readings')
        r=run(assess,*a,t)
        self.assertEqual(r['status'],'no_compatible_model')
        self.assertEqual(set(r['budget_frontier'][-1]['properties'].values()),{'no_compatible_model'})

    def test_guards_never_promoted(self):
        r=check();self.assertTrue(r['terminal_certification_sha256'])
        self.assertFalse(any(r[k] for k in GUARDS))

    def test_pins(self):
        a=fixture();t=transcript(a);params=[v for obj in (*a,t) for v in (obj,_digest(obj))]
        for i in (1,3,5,7,9):
            q=params.copy();q[i]='0'*64
            with self.assertRaises(ValueError):assess(*q)

    def test_invalid_transcript(self):
        a=fixture()
        for case in ('order','bool','extra','old_binding'):
            t=transcript(a)
            if case=='order':t['observations'].reverse()
            elif case=='bool':t['observations'][0]['observed']=True
            elif case=='extra':t['observations'].append(t['observations'][0])
            else:t['binding_sha256']=run(old_prepare,*a[:3])['binding_sha256']
            with self.assertRaises(ValueError):run(assess,*a,t)

    def invalid(self, fn):
        a=fixture();fn(a[3])
        with self.assertRaises(ValueError):run(prepare,*a)

    def test_reject_foreign_binding(self):
        self.invalid(lambda e:e.update(integrity_binding_sha256='0'*64))

    def test_reject_duplicate_id(self):
        self.invalid(lambda e:e['groups'][1].update(id='marker'))

    def test_reject_duplicate_footprint(self):
        self.invalid(lambda e:e['groups'][1].update(targets=e['groups'][0]['targets']))

    def test_reject_reserved_or_unselected_target(self):
        self.invalid(lambda e:e['groups'][1].update(targets=['d']))
        self.invalid(lambda e:e['groups'][1].update(targets=['repeat0']))

    def test_reject_cost_bool(self):
        self.invalid(lambda e:e['groups'][0].update(cost=True))

    def test_reject_budget_bool_and_overflow(self):
        for b in (True,-1,3):
            self.invalid(lambda e:e.update(max_budget=b))

    def test_reject_duplicate_targets(self):
        self.invalid(lambda e:e['groups'][1].update(targets=['challenge0','challenge0']))

    def test_reject_empty_groups(self):
        self.invalid(lambda e:e.update(groups=[]))

    def test_e058_restricted_policy_rejected(self):
        c,d,p=prior_fixture('trusted_markers');a=fixture()
        with self.assertRaises(ValueError):run(prepare,c,d,p,a[3])

    def test_envelope_change_requires_new_transcript(self):
        a=fixture();t=transcript(a);a[3]['max_budget']=1
        with self.assertRaises(ValueError):run(assess,*a,t)

    def test_cli(self):
        a=fixture();t=transcript(a)
        with tempfile.TemporaryDirectory() as tmp:
            args=[]
            for name,obj in zip(('contract','design','policy','envelope','transcript'),(*a,t)):
                path=Path(tmp)/f'{name}.json';path.write_text(json.dumps(obj))
                args += ['--'+name,str(path),'--'+name+'-sha256',_digest(obj)]
            r=subprocess.run([sys.executable,'-m','athenas_zero','assess-adversarial-certification',*args],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);j=json.loads(r.stdout)
            self.assertEqual(j['version'],'0.2.40');self.assertEqual(j['budget_frontier'],run(assess,*a,t)['budget_frontier'])


if __name__=='__main__':unittest.main()
