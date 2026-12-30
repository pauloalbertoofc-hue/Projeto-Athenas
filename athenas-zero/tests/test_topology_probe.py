"""E-037 overlapping constraints, topology alternatives and fail-closed CLI."""
import unittest
import json
import os
import subprocess
import sys
import tempfile
from copy import deepcopy
from itertools import product
from pathlib import Path
from athenas_zero.topology_probe import plan, read_contract
from athenas_zero.grouped_probe import plan as grouped_plan
from athenas_zero.portuguese import _digest


def group(name,probes,e):
    return {'id':name,'probes':list(probes),'max_errors':e}


def config(name,groups,e=2):
    return {'id':name,'global_max_errors':e,'groups':groups}


def defaults():
    return [config('c0',[group('g0','ab',0),group('g1','cd',2)]),
            config('c1',[group('g0','ac',0),group('g1','bd',2)])]


def ct(patterns=((0,0,0,0),(1,1,1,1)), configs=None, costs=(1,1,1,1), available=(True,)*4, budget=4):
    p=[{'id':chr(97+i),'cost':cost,'available':a} for i,(cost,a) in enumerate(zip(costs,available))]
    return {'schema':1,'kind':'finite_topology_binary_probe','budget':budget,'probes':p,
            'hypotheses':[{'id':f'h{i}','predictions':{x['id']:v for x,v in zip(p,row)}} for i,row in enumerate(patterns)],
            'configurations':defaults() if configs is None else configs}


def transcript(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}


def run(c,obs=(),mode='optimal'):
    t=transcript(c,obs)
    return plan(c,_digest(c),t,_digest(t),mode)


class TopologyTests(unittest.TestCase):
    def setUp(self):
        self.c=ct()
    def test_initial(self):
        o=run(self.c)
        self.assertEqual(o['survivors'],['h0','h1'])
        self.assertEqual(o['minimum_guaranteed_identification_cost'],1)
        self.assertEqual(o['recommendation']['probe'],'a')
    def test_union_not_intersection(self):
        o=run(self.c,[('b',1),('c',0)])
        self.assertEqual(o['survivors_by_configuration'],{'c0':['h1'],'c1':['h0']})
        self.assertEqual(o['survivors'],['h0','h1'])
        self.assertEqual(o['survivors_under_every_configuration'],[])
        self.assertEqual(o['configuration_sensitive_hypotheses'],['h0','h1'])
    def test_no_switch_mid_history(self):
        c=ct(patterns=((0,0,0,0),))
        o=run(c,[('b',1),('c',1)])
        self.assertEqual(o['status'],'inconsistent_under_all_configurations')
        self.assertEqual(o['survivors'],[])
        self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_one_overlap_counts_twice_locally_once_globally(self):
        c=ct(patterns=((0,0,0,0),),configs=[config('c0',[group('g0','ab',1),group('g1','ac',1),group('g2','d',1)],1)])
        o=run(c,[('a',1)])
        d=o['discrepancies_by_hypothesis']['h0']
        self.assertEqual(d['total'],1)
        self.assertEqual(d['by_configuration']['c0']['by_group'],{'g0':1,'g1':1,'g2':0})
        self.assertFalse(d['by_configuration']['c0']['global_exceeded'])
        self.assertEqual(o['survivors'],['h0'])
    def test_overlapping_restriction_excludes_joint_errors(self):
        p=[group('g0','ab',1),group('g1','cd',1)]
        c=ct(patterns=((0,0,0,0),),configs=[config('c0',p+[group('cross','ac',1)])])
        o=run(c,[('a',1),('c',1)])
        self.assertEqual(o['survivors'],[])
        self.assertEqual(o['discrepancies_by_hypothesis']['h0']['by_configuration']['c0']['violated_groups'],['cross'])
        c['configurations'][0]['groups']=p
        self.assertEqual(run(c,[('a',1),('c',1)])['survivors'],['h0'])
    def test_global_limit(self):
        c=ct(patterns=((0,0,0,0),),configs=[config('c0',[group('g0','ab',2),group('g1','cd',2)],1)])
        self.assertEqual(run(c,[('a',1),('d',1)])['survivors'],[])
    def test_one_configuration_inconsistent(self):
        c=ct(patterns=((0,0,0,0),))
        o=run(c,[('b',1)])
        self.assertEqual(o['inconsistent_configurations'],['c0'])
        self.assertEqual(o['compatible_configurations'],['c1'])
        self.assertEqual(o['configurations_by_hypothesis'],{'h0':['c1']})
    def test_all_hypotheses_keys_including_eliminated(self):
        o=run(self.c,[('a',1)])
        self.assertEqual(o['configurations_by_hypothesis'],{'h0':[],'h1':['c0','c1']})
    def test_co_membership_diagnostic(self):
        o=run(self.c)
        pairs={tuple(p['probes']):p for p in o['constraint_co_membership_pairs']}
        self.assertEqual(pairs['a','b']['status'],'configuration_sensitive')
        self.assertEqual(pairs['a','b']['co_member_in'],['c0'])
        self.assertEqual(pairs['a','b']['not_co_member_in'],['c1'])
        self.assertEqual(pairs['a','d']['status'],'not_co_member_in_any_compatible_configuration')
    def test_co_membership_conditioned(self):
        c=ct(patterns=((0,0,0,0),))
        o=run(c,[('b',1)])
        p=next(p for p in o['constraint_co_membership_pairs'] if p['probes']==['a','c'])
        self.assertEqual(p['status'],'co_member_in_every_compatible_configuration')
    def test_co_membership_no_compatible(self):
        o=run(ct(patterns=((0,0,0,0),)),[('a',1)])
        self.assertTrue(all(p['status']=='no_compatible_configuration' for p in o['constraint_co_membership_pairs']))
    def test_configuration_equivalence(self):
        c=ct(configs=[defaults()[0],{**defaults()[0],'id':'duplicate'}])
        o=run(c)
        self.assertEqual(o['conditional_configuration_equivalence_classes'],[['c0','duplicate']])
        self.assertEqual(o['minimum_guaranteed_identification_cost'],1)
    def test_configurations_not_equivalent(self):
        self.assertEqual(run(self.c)['conditional_configuration_equivalence_classes'],[['c0'],['c1']])
    def test_config_order_invariant(self):
        o=run(self.c);self.c['configurations'].reverse();q=run(self.c)
        for k in ('survivors','survivors_by_configuration','recommendation','constraint_co_membership_pairs',
                  'minimum_guaranteed_identification_cost','optimal_worst_residual'):
            self.assertEqual(o[k],q[k])
    def test_group_order_invariant(self):
        o=run(self.c);self.c['configurations'][0]['groups'].reverse()
        self.assertEqual(o['recommendation'],run(self.c)['recommendation'])
    def test_redundant_constraints_dont_count_as_votes(self):
        o=run(self.c)
        self.c['configurations'][0]['groups'].append(group('loose','abcd',2))
        q=run(self.c)
        self.assertEqual(o['recommendation'],q['recommendation'])
        self.assertEqual(o['survivors'],q['survivors'])
    def test_all_available_false(self):
        o=run(ct(available=(False,)*4))
        self.assertEqual(o['status'],'indistinguishable_under_topology_envelope')
    def test_identical_pred(self):
        o=run(ct(patterns=((0,)*4,(0,)*4)))
        self.assertEqual(o['accessible_response_equivalence_classes'],[['h0','h1']])
    def test_underbudget(self):
        o=run(ct(budget=0))
        self.assertEqual(o['status'],'budget_limited')
        self.assertFalse(o['guaranteed_identification_within_budget'])
    def test_overlap_between_hypotheses(self):
        c=ct(patterns=((0,)*4,(0,1,0,0)))
        o=run(c)
        self.assertTrue(o['overlapping_response_pairs'])
        self.assertIsNone(o['minimum_guaranteed_identification_cost'])
    def test_branch_exact(self):
        o=run(self.c);p=o['recommendation']['probe']
        for y in (0,1):
            q=run(self.c,[(p,y)])
            self.assertEqual(o['recommendation']['branches'][str(y)]['survivors_by_configuration'],q['survivors_by_configuration'])
    def test_all_flags_false(self):
        o=run(self.c)
        for k in ('error_bounds_verified','source_topology_verified','source_independence_verified','observations_acquired','hypothesis_truth_verified'):
            self.assertIs(o[k],False)
    def test_direct_exhaustive(self):
        c=ct(configs=[config('c0',[group('g0','ab',1),group('g1','cd',1),group('cross','ac',1)]),defaults()[1]])
        for s in product((None,0,1),repeat=4):
            obs=[(p,y) for p,y in zip('abcd',s) if y is not None]
            expected={}
            for config_ in c['configurations']:
                names=[]
                for h in c['hypotheses']:
                    flips={p for p,y in obs if h['predictions'][p]!=y}
                    if len(flips)<=config_['global_max_errors'] and all(len(flips.intersection(g['probes']))<=g['max_errors'] for g in config_['groups']):
                        names.append(h['id'])
                expected[config_['id']]=names
            self.assertEqual(run(c,obs)['survivors_by_configuration'],expected)
    def test_fixed_partition_control_all_histories(self):
        c=ct(configs=[defaults()[0],config('c1',[group('g0','ab',1),group('g1','cd',0)])])
        old={k:c[k] for k in ('schema','budget','probes','hypotheses')}
        old.update(kind='finite_grouped_binary_probe',origins={'a':'g0','b':'g0','c':'g1','d':'g1'},
                   profiles=[{'id':p['id'],'global_max_errors':p['global_max_errors'],'group_max_errors':{g['id']:g['max_errors'] for g in p['groups']}} for p in c['configurations']])
        for s in product((None,0,1),repeat=4):
            obs=[(p,y) for p,y in zip('abcd',s) if y is not None]
            t=transcript(old,obs);a=grouped_plan(old,_digest(old),t,_digest(t));b=run(c,obs)
            for k in ('survivors','optimal_worst_residual','minimum_guaranteed_identification_cost'):
                self.assertEqual(a[k],b[k])
    def bad(self,mutate):
        c=deepcopy(self.c);mutate(c)
        with self.assertRaises(ValueError):run(c)
    def test_wrong_kind(self):self.bad(lambda c:c.update(kind='finite_grouped_binary_probe'))
    def test_empty_configs(self):self.bad(lambda c:c.update(configurations=[]))
    def test_too_many_configs(self):self.bad(lambda c:c.update(configurations=[{**defaults()[0],'id':f'c{i}'} for i in range(5)]))
    def test_duplicate_configs(self):self.bad(lambda c:c['configurations'].append(defaults()[0]))
    def test_extra_config_field(self):self.bad(lambda c:c['configurations'][0].update(probability=1))
    def test_bool_global(self):self.bad(lambda c:c['configurations'][0].update(global_max_errors=True))
    def test_excess_global(self):self.bad(lambda c:c['configurations'][0].update(global_max_errors=3))
    def test_negative_global(self):self.bad(lambda c:c['configurations'][0].update(global_max_errors=-1))
    def test_groups_empty(self):self.bad(lambda c:c['configurations'][0].update(groups=[]))
    def test_groups_too_many(self):self.bad(lambda c:c['configurations'][0].update(groups=[group(f'g{i}','ab',1) for i in range(13)]))
    def test_duplicate_group_id(self):self.bad(lambda c:c['configurations'][0]['groups'].append(group('g0','ac',1)))
    def test_duplicate_subset(self):self.bad(lambda c:c['configurations'][0]['groups'].append(group('copy','ba',0)))
    def test_empty_subset(self):self.bad(lambda c:c['configurations'][0]['groups'].append(group('g2','',0)))
    def test_repeated_probe_in_group(self):self.bad(lambda c:c['configurations'][0]['groups'][0].update(probes=['a','a','b']))
    def test_unknown_probe(self):self.bad(lambda c:c['configurations'][0]['groups'][0]['probes'].append('z'))
    def test_uncovered_probe(self):self.bad(lambda c:c['configurations'][0]['groups'][0].update(probes=['a']))
    def test_uncovered_blocked_probe(self):
        c=ct(available=(True,False,True,True));c['configurations'][0]['groups'][0].update(probes=['a'])
        with self.assertRaises(ValueError):run(c)
    def test_bool_group(self):self.bad(lambda c:c['configurations'][0]['groups'][0].update(max_errors=True))
    def test_excess_group(self):self.bad(lambda c:c['configurations'][0]['groups'][0].update(max_errors=3))
    def test_invalid_pin(self):
        with self.assertRaises(ValueError):read_contract(self.c,'0'*64)
    def test_bad_transcript_pin(self):
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),transcript(self.c),'0'*64)
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):run(self.c,mode='random')
    def test_duplicate_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',1)])
    def test_inaccessible_observation(self):
        with self.assertRaises(ValueError):run(ct(available=(False,True,True,True)),[('a',0)])
    def test_budget_exceeded(self):
        with self.assertRaises(ValueError):run(ct(budget=0),[('a',0)])
    def test_history_bound_to_contract(self):
        t=transcript(self.c)
        c=ct(budget=3)
        with self.assertRaises(ValueError):plan(c,_digest(c),t,_digest(t))


class TopologyCLI(unittest.TestCase):
    def invoke(self,c,obs=(),contract_pin=None,transcript_pin=None):
        t=transcript(c,obs)
        with tempfile.TemporaryDirectory() as d:
            cp=Path(d)/'contract.json';tp=Path(d)/'transcript.json'
            cp.write_text(json.dumps(c));tp.write_text(json.dumps(t))
            root=Path(__file__).resolve().parents[1]
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-topology-probe',
                '--probe-contract',str(cp),'--probe-contract-sha256',contract_pin or _digest(c),
                '--transcript',str(tp),'--transcript-sha256',transcript_pin or _digest(t)],
                env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)
    def test_cli_request_matches_api(self):
        c=ct();r=self.invoke(c)
        self.assertEqual(r.returncode,0);o=json.loads(r.stdout)
        self.assertEqual(o['version'],'0.2.19')
        self.assertEqual({k:o[k] for k in run(c)},run(c))
    def test_cli_identified(self):
        r=self.invoke(ct(),[('a',1)])
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['survivors'],['h1'])
    def test_cli_budget_limited(self):
        r=self.invoke(ct(budget=0))
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'budget_limited')
    def test_cli_inconsistent(self):
        r=self.invoke(ct(patterns=((0,0,0,0),)),[('a',1)])
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'inconsistent_under_all_configurations')
    def test_cli_bad_contract_pin(self):
        r=self.invoke(ct(),contract_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_bad_history_pin(self):
        r=self.invoke(ct(),transcript_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_bad_config(self):
        c=ct();c['configurations'][0]['groups'][0]['max_errors']=3
        r=self.invoke(c)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

if __name__=='__main__':
    unittest.main()
