"""E-062 sealed policy, conditional margins and non-promotion."""
from copy import deepcopy
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from athenas_zero.failure_sensitivity import prepare, assess, _minimum, _select, GUARDS
from athenas_zero.structural_robustness import prepare as old_prepare, assess as old_assess
from athenas_zero.portuguese import _digest

DATA=Path(__file__).resolve().parents[1]/'data'/'failure_sensitivity_v1'
CASES=json.loads((DATA/'cases_calibration.json').read_text())
OUT=json.loads((DATA/'outcomes_calibration.json').read_text())
KEYS=('contract','design','policy','envelope','extension','catalog','strategy','sensitivity')


def run(fn,*objs):
    return fn(*(v for o in objs for v in (o,_digest(o))))


def fixture(size=2):
    return [deepcopy(next(c for c in CASES if c['size']==size)[k]) for k in KEYS]


def transcript(a,scenario='common_plus_old_overlimit',prefix=None):
    c=next(c for c in CASES if c['contract']==a[0])
    old=run(old_prepare,*a[:-1])
    values=OUT[c['id']][scenario]
    obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in old['binding']['schedule'][:prefix]]
    return {'schema':1,'binding_sha256':old['binding_sha256'],'observations':obs}


def result(scenario='common_plus_old_overlimit',size=2,prefix=None):
    a=fixture(size)
    return run(assess,*a,transcript(a,scenario,prefix))


class SensitivityTests(unittest.TestCase):
    def test_unchanged_schedule(self):
        a=fixture()
        p=run(prepare,*a);old=run(old_prepare,*a[:-1])
        self.assertEqual(p['binding']['schedule'],old['binding']['schedule'])
        self.assertEqual(p['total_experimental_cost'],old['total_experimental_cost'])
        self.assertEqual(p['additional_acquisition_cost'],old['additional_cost'])

    def test_exact_terminal_nominal_equivalence(self):
        for size in (2,3,4):
            a=fixture(size);t=transcript(a)
            z=run(assess,*a,t);r=run(old_assess,*a[:-1],t)
            self.assertEqual(z['baseline_properties'],r['properties'])
            self.assertEqual(z['budget_frontier'][2]['compatible_quadruple_count'],r['compatible_quadruple_count'])
            self.assertEqual(z['budget_frontier'][2]['conditional_observable_consensus'],r['conditional_observable_consensus'])

    def test_monotone_frontier(self):
        rows=result()['budget_frontier'];counts=[x['compatible_quadruple_count'] for x in rows]
        self.assertEqual(counts,sorted(counts))
        for a,b in zip(rows[2:],rows[3:]):
            for p,v in a['selective_properties'].items():
                if not v.startswith('certified_'):
                    self.assertFalse(b['selective_properties'][p].startswith('certified_'))

    def test_guard_nominal_equivalent(self):
        r=result()
        self.assertEqual(r['budget_frontier'][2]['selective_properties'],r['baseline_properties'])

    def test_cost_three_countermodel(self):
        r=result();m=r['property_margins']['channel_compromise']
        self.assertEqual((m['status'],m['minimum_opposing_cost'],m['margin']),('exact_within_horizon',3,1))
        self.assertEqual(m['opposing_witness']['quadruple'][1],'intact')
        self.assertEqual(m['opposing_witness']['cost'],3)
        self.assertEqual(r['guarded_properties']['channel_compromise'],'abstain_fragile')

    def test_horizon_censoring(self):
        a=fixture();a[-1]['horizon']=2;a[-1]['guard_budget']=2
        r=run(assess,*a,transcript(a));m=r['property_margins']['channel_compromise']
        self.assertEqual(m['status'],'right_censored')
        self.assertIsNone(m['minimum_opposing_cost'])
        self.assertIsNone(m['margin'])
        self.assertEqual(m['margin_lower_bound'],1)
        self.assertIsNone(m['opposing_witness'])

    def test_longer_horizon_same_guard(self):
        a=fixture();t=transcript(a);r=run(assess,*a,t)
        a[-1]['horizon']=5
        z=run(assess,*a,t)
        self.assertEqual(z['guarded_properties'],r['guarded_properties'])
        self.assertEqual(z['budget_frontier'][:5],r['budget_frontier'])

    def test_guard_budget_four(self):
        a=fixture();a[-1]['guard_budget']=4
        r=run(assess,*a,transcript(a))
        self.assertEqual(r['guarded_properties'],r['budget_frontier'][4]['selective_properties'])

    def test_point_overflow_conflict_never_certifies(self):
        r=result('point_overflow')
        self.assertEqual(r['status'],'no_nominal_model')
        self.assertEqual(set(r['guarded_properties'].values()),{'abstain_no_nominal_model'})
        self.assertTrue(all(x['compatible_quadruple_count']==0 for x in r['budget_frontier']))

    def test_guard_never_reactivates_from_no_model(self):
        self.assertEqual(_select({'p':'no_compatible_model'},{'p':'certified_true'}),{'p':'abstain_no_nominal_model'})

    def test_guard_preserves_nominal_ambiguity(self):
        self.assertEqual(_select({'p':'ambiguous'},{'p':'ambiguous'}),{'p':'ambiguous'})

    def test_empty_prefix(self):
        r=result(prefix=0)
        self.assertFalse(r['complete'])
        self.assertEqual(set(r['guarded_properties'].values()),{'await_measurements'})
        self.assertTrue(all(m['minimum_opposing_cost'] is None for m in r['property_margins'].values()))
        self.assertIsNone(r['terminal_sensitivity_sha256'])

    def test_nonempty_prefix(self):
        r=result(prefix=3)
        self.assertEqual(r['observation_count'],3)
        self.assertEqual(r['next_observation'],r['plan']['binding']['schedule'][3])
        self.assertEqual(set(r['guarded_properties'].values()),{'await_measurements'})

    def test_terminal_hash_guards(self):
        r=result()
        self.assertEqual(r['terminal_sensitivity_sha256'],_digest({k:v for k,v in r.items() if k!='terminal_sensitivity_sha256'}))
        self.assertFalse(any(r[k] for k in GUARDS))

    def test_binding_changes_if_guard_changes(self):
        a=fixture();p=run(prepare,*a);a[-1]['guard_budget']=4
        z=run(prepare,*a)
        self.assertNotEqual(p['binding_sha256'],z['binding_sha256'])
        self.assertEqual(p['binding']['structural_binding_sha256'],z['binding']['structural_binding_sha256'])

    def test_invalid_policy_fields(self):
        for field,value in [('horizon',7),('horizon',True),('horizon',1),('guard_budget',5),('guard_budget',1),('guard_budget',True),('structural_binding_sha256','0'*64),('kind','other')]:
            with self.subTest(field=field,value=value):
                a=fixture();a[-1][field]=value
                with self.assertRaises(ValueError):
                    run(prepare,*a)

    def test_catalog_all_structures_required(self):
        a=fixture();a[-2]['structure_ids']=['separated'];a[-1]['structural_binding_sha256']=run(old_prepare,*a[:-1])['binding_sha256']
        with self.assertRaises(ValueError):
            run(prepare,*a)

    def test_bad_policy_extra(self):
        a=fixture();a[-1]['labels']={'truth':True}
        with self.assertRaises(ValueError):
            run(prepare,*a)

    def test_all_pins(self):
        a=fixture();t=transcript(a);args=[v for obj in (*a,t) for v in (obj,_digest(obj))]
        for i in range(1,len(args),2):
            x=args.copy();x[i]='0'*64
            with self.assertRaises(ValueError):
                assess(*x)

    def test_bad_transcript_schema(self):
        a=fixture();t=transcript(a);t['schema']=True
        with self.assertRaises(ValueError):
            run(assess,*a,t)

    def test_wrong_binding(self):
        a=fixture();t=transcript(a);t['binding_sha256']=run(prepare,*a)['binding_sha256']
        with self.assertRaises(ValueError):
            run(assess,*a,t)

    def test_invalid_observations(self):
        a=fixture()
        for kind in ('bool','out_of_order','too_many','not_binary'):
            t=transcript(a)
            if kind=='bool':t['observations'][0]['observed']=True
            elif kind=='out_of_order':t['observations'].reverse()
            elif kind=='too_many':t['observations'].append(t['observations'][0])
            else:t['observations'][0]['observed']=2
            with self.assertRaises(ValueError):
                run(assess,*a,t)

    def test_minimum_canonical(self):
        options=((0,(),0),(1,('a',),1),(1,('b',),2),(2,('c',),3))
        caps={('x','y'):0};m={('x','y'):3}
        r=_minimum(3,m,caps,options,('p','q'))
        self.assertEqual(r['cost'],2)
        self.assertEqual(r['failed_group_ids'],['c'])

    def test_minimum_local_allowance(self):
        caps={('x','y'):1};m={('x','y'):3};options=((0,(),0),(1,('a',),1))
        r=_minimum(3,m,caps,options,('p','q'))
        self.assertEqual(r['cost'],1)
        self.assertEqual(r['residual_discrepancies'][0]['targets'],['q'])

    def test_minimum_outside_horizon_not_claimed_impossible(self):
        self.assertIsNone(_minimum(3,{('x','y'):3},{('x','y'):0},((0,(),0),(1,('a',),1)),('p','q')))

    def test_cli(self):
        a=fixture();t=transcript(a)
        with tempfile.TemporaryDirectory() as tmp:
            args=[]
            for n,o in zip((*KEYS,'transcript'),(*a,t)):
                p=Path(tmp)/f'{n}.json';p.write_text(json.dumps(o));args+=['--'+n,str(p),'--'+n+'-sha256',_digest(o)]
            r=subprocess.run([sys.executable,'-m','athenas_zero','assess-failure-sensitivity',*args],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            out=json.loads(r.stdout)
            self.assertEqual(out['version'],'0.2.42')
            self.assertEqual(out['guarded_properties'],run(assess,*a,t)['guarded_properties'])


if __name__=='__main__':
    unittest.main()
