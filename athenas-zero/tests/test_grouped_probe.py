"""E-036: source-partition envelope, independent finite checks, fail-closed input."""
import unittest
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from copy import deepcopy
from itertools import product
from athenas_zero.grouped_probe import plan, read_contract
from athenas_zero.noisy_probe import plan as old_plan
from athenas_zero.portuguese import _digest


def profile(name='p0', e=1, a=1, b=0):
    return {'id':name,'global_max_errors':e,'group_max_errors':{'g0':a,'g1':b}}


def ct(patterns=((0,0,0,0),(1,1,1,1)), profiles=None, costs=(1,1,1,1), available=(True,True,True,True), budget=4):
    p=[{'id':chr(97+i),'cost':cost,'available':a} for i,(cost,a) in enumerate(zip(costs,available))]
    return {'schema':1,'kind':'finite_grouped_binary_probe','budget':budget,'probes':p,
            'hypotheses':[{'id':f'h{i}','predictions':{x['id']:v for x,v in zip(p,row)}} for i,row in enumerate(patterns)],
            'origins':{x['id']:'g'+str(i%2) for i,x in enumerate(p)},
            'profiles':profiles if profiles is not None else [profile()]}


def transcript(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}


def run(c,obs=(),mode='optimal'):
    t=transcript(c,obs)
    return plan(c,_digest(c),t,_digest(t),mode)


class GroupedProbeTests(unittest.TestCase):
    def setUp(self):
        self.c=ct(profiles=[profile(),profile('p1',1,0,1)])
    def test_initial(self):
        o=run(self.c)
        self.assertEqual(o['survivors'],['h0','h1'])
        self.assertEqual(o['minimum_guaranteed_identification_cost'],3)
        self.assertEqual(o['status'],'request_observation')
    def test_group_restriction(self):
        o=run(ct(),[('b',1)])
        self.assertEqual(o['survivors'],['h1'])
        self.assertEqual(o['status'],'identified_under_profile_envelope')
    def test_union_not_intersection(self):
        o=run(self.c,[('a',0),('b',1)])
        self.assertEqual(o['survivors_by_profile'],{'p0':['h1'],'p1':['h0']})
        self.assertEqual(o['survivors'],['h0','h1'])
        self.assertEqual(o['survivors_under_every_profile'],[])
        self.assertEqual(o['profile_sensitive_hypotheses'],['h0','h1'])
    def test_profile_cannot_switch(self):
        c=ct(patterns=((0,0,0,0),),profiles=[profile('p0',2,2,0),profile('p1',2,0,2)])
        o=run(c,[('a',1),('b',1)])
        self.assertEqual(o['status'],'inconsistent_under_all_profiles')
        self.assertEqual(o['inconsistent_profiles'],['p0','p1'])
        self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_global_bound_matters(self):
        c=ct(patterns=((0,0,0,0),),profiles=[profile('p0',1,2,2)])
        self.assertEqual(run(c,[('a',1),('b',1)])['survivors'],[])
    def test_local_bound_matters(self):
        c=ct(patterns=((0,0,0,0),),profiles=[profile('p0',2,1,2)])
        self.assertEqual(run(c,[('a',1),('c',1)])['survivors'],[])
    def test_two_correlated_flips_allowed(self):
        c=ct(patterns=((0,0,0,0),),profiles=[profile('p0',2,2,0)])
        self.assertEqual(run(c,[('a',1),('c',1)])['survivors'],['h0'])
    def test_inconsistent_profile_does_not_eliminate_union(self):
        c=ct(patterns=((0,0,0,0),),profiles=self.c['profiles'])
        o=run(c,[('a',1)])
        self.assertEqual(o['inconsistent_profiles'],['p1'])
        self.assertEqual(o['survivors'],['h0'])
        self.assertEqual(o['survivors_under_every_profile'],[])
    def test_discrepancies_even_eliminated(self):
        o=run(ct(),[('b',1)])
        self.assertEqual(o['discrepancies_by_hypothesis']['h0'],{'total':1,'by_origin':{'g0':0,'g1':1}})
    def test_deduplicate_profile_words(self):
        c=ct();o=run(c)
        c['profiles'].append(profile('duplicate'))
        q=run(c)
        for k in ('survivors','optimal_worst_residual','minimum_guaranteed_identification_cost','overlapping_response_pairs','status'):
            self.assertEqual(o[k],q[k])
        self.assertEqual(o['recommendation']['probe'],q['recommendation']['probe'])
    def test_reorder_profiles_invariant(self):
        o=run(self.c,[('a',1)])
        self.c['profiles'].reverse()
        q=run(self.c,[('a',1)])
        for k in ('survivors','survivors_by_profile','optimal_worst_residual','minimum_guaranteed_identification_cost','recommendation'):
            self.assertEqual(o[k],q[k])
    def test_history_order_invariant(self):
        self.assertEqual(run(self.c,[('a',0),('b',1)])['survivors_by_profile'],run(self.c,[('b',1),('a',0)])['survivors_by_profile'])
    def test_pair_overlap_cross_profile(self):
        c=ct(patterns=((0,0,0,0),(1,1,0,0)),profiles=self.c['profiles'])
        o=run(c)
        self.assertTrue(o['overlapping_response_pairs'])
        self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_identical_predictions(self):
        c=ct(patterns=((0,0,0,0),(0,0,0,0)))
        o=run(c);self.assertEqual(o['status'],'indistinguishable_under_profile_envelope')
        self.assertEqual(o['accessible_response_equivalence_classes'],[['h0','h1']])
    def test_no_access(self):
        o=run(ct(available=(False,)*4))
        self.assertEqual(o['status'],'indistinguishable_under_profile_envelope')
        self.assertEqual(o['remaining_accessible_probes'],[])
    def test_budget_zero(self):
        o=run(ct(budget=0))
        self.assertEqual(o['status'],'budget_limited')
        self.assertEqual(o['optimal_worst_residual'],2)
    def test_expensive_trusted(self):
        c=ct(costs=(1,3,1,4),budget=2);o=run(c)
        self.assertEqual(o['minimum_guaranteed_identification_cost'],3)
        self.assertFalse(o['guaranteed_identification_within_budget'])
    def test_flags_false(self):
        o=run(self.c)
        for k in ('error_bounds_verified','origin_assignments_verified','observations_acquired','hypothesis_truth_verified'):
            self.assertIs(o[k],False)
    def test_branch_profiles(self):
        o=run(self.c);p=o['recommendation']['probe']
        for y in (0,1):
            q=run(self.c,[(p,y)])
            r=o['recommendation']['branches'][str(y)]
            self.assertEqual(r['survivors_by_profile'],q['survivors_by_profile'])
            self.assertEqual(r['survivors'],q['survivors'])
    def test_upper_bound_size(self):
        c=ct(patterns=tuple(product((0,1),repeat=4)))
        self.assertEqual(len(run(c)['survivors']),16)
    def test_exhaustive_direct_counts(self):
        c=self.c
        for state in product((None,0,1),repeat=4):
            obs=[(p,y) for p,y in zip('abcd',state) if y is not None]
            expected={}
            for profile_ in c['profiles']:
                names=[]
                for h in c['hypotheses']:
                    flips=[p for p,y in obs if h['predictions'][p]!=y]
                    if len(flips)<=profile_['global_max_errors'] and all(sum(c['origins'][p]==g for p in flips)<=lim for g,lim in profile_['group_max_errors'].items()):
                        names.append(h['id'])
                expected[profile_['id']]=names
            self.assertEqual(run(c,obs)['survivors_by_profile'],expected)
    def test_global_control_exhaustive(self):
        c=ct(profiles=[profile('p0',1,1,1)])
        old={k:c[k] for k in ('schema','probes','hypotheses','budget')}
        old.update(kind='finite_noisy_binary_probe',max_errors=1)
        for state in product((None,0,1),repeat=4):
            obs=[(p,y) for p,y in zip('abcd',state) if y is not None]
            t=transcript(old,obs);old_o=old_plan(old,_digest(old),t,_digest(t));o=run(c,obs)
            for key in ('survivors','optimal_worst_residual','minimum_guaranteed_identification_cost'):
                self.assertEqual(o[key],old_o[key])
    def bad(self,mutate):
        c=deepcopy(self.c);mutate(c)
        with self.assertRaises(ValueError):run(c)
    def test_wrong_kind(self):self.bad(lambda c:c.update(kind='finite_binary_probe'))
    def test_empty_profiles(self):self.bad(lambda c:c.update(profiles=[]))
    def test_too_many_profiles(self):self.bad(lambda c:c.update(profiles=[profile('p'+str(i)) for i in range(5)]))
    def test_duplicate_profile_id(self):self.bad(lambda c:c['profiles'].append(profile()))
    def test_profile_extra_field(self):self.bad(lambda c:c['profiles'][0].update(probability=1))
    def test_global_bool(self):self.bad(lambda c:c['profiles'][0].update(global_max_errors=True))
    def test_global_oversize(self):self.bad(lambda c:c['profiles'][0].update(global_max_errors=3))
    def test_global_negative(self):self.bad(lambda c:c['profiles'][0].update(global_max_errors=-1))
    def test_group_negative(self):self.bad(lambda c:c['profiles'][0]['group_max_errors'].update(g0=-1))
    def test_group_missing(self):self.bad(lambda c:c['profiles'][0]['group_max_errors'].pop('g1'))
    def test_group_extra(self):self.bad(lambda c:c['profiles'][0]['group_max_errors'].update(g2=1))
    def test_group_bool(self):self.bad(lambda c:c['profiles'][0]['group_max_errors'].update(g0=True))
    def test_missing_origin(self):self.bad(lambda c:c['origins'].pop('a'))
    def test_extra_origin(self):self.bad(lambda c:c['origins'].update(z='g1'))
    def test_origin_invalid(self):self.bad(lambda c:c['origins'].update(a=['g0','g1']))
    def test_invalid_pin(self):
        with self.assertRaises(ValueError):read_contract(self.c,'0'*64)
    def test_wrong_transcript_pin(self):
        t=transcript(self.c)
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),t,'0'*64)
    def test_transcript_wrong_contract(self):
        t=transcript(ct())
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),t,_digest(t))
    def test_spending_exceeded(self):
        with self.assertRaises(ValueError):run(ct(budget=0),[('a',1)])
    def test_repeated_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',0)])
    def test_unavailable_observation(self):
        with self.assertRaises(ValueError):run(ct(available=(False,True,True,True)),[('a',0)])
    def test_bool_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',True)])
    def test_mode_invalid(self):
        with self.assertRaises(ValueError):run(self.c,mode='unknown')

class GroupedProbeCLI(unittest.TestCase):
    def invoke(self,c,obs=(),contract_pin=None,transcript_pin=None):
        t=transcript(c,obs)
        with tempfile.TemporaryDirectory() as d:
            cp=Path(d)/'contract.json';tp=Path(d)/'transcript.json'
            cp.write_text(json.dumps(c));tp.write_text(json.dumps(t))
            root=Path(__file__).resolve().parents[1]
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-grouped-probe',
                '--probe-contract',str(cp),'--probe-contract-sha256',contract_pin or _digest(c),
                '--transcript',str(tp),'--transcript-sha256',transcript_pin or _digest(t)],
                env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)
    def test_cli_request_matches_api(self):
        c=ct();r=self.invoke(c)
        self.assertEqual(r.returncode,0);o=json.loads(r.stdout)
        self.assertEqual(o['version'],'0.2.27')
        self.assertEqual({k:o[k] for k in run(c)},run(c))
    def test_cli_identified(self):
        r=self.invoke(ct(),[('b',1)])
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['survivors'],['h1'])
    def test_cli_budget_limited(self):
        r=self.invoke(ct(budget=0))
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'budget_limited')
    def test_cli_inconsistent(self):
        r=self.invoke(ct(patterns=((0,0,0,0),)),[('b',1)])
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'inconsistent_under_all_profiles')
    def test_cli_bad_contract_pin(self):
        r=self.invoke(ct(),contract_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_bad_history_pin(self):
        r=self.invoke(ct(),transcript_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_invalid_profile(self):
        c=ct();c['profiles'][0]['group_max_errors']['g0']=3
        r=self.invoke(c)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

if __name__=='__main__':
    unittest.main()
