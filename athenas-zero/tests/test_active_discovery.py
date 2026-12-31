"""E-044: bounded planning before proposal, immutable handoff and independent validation."""
from copy import deepcopy
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from athenas_zero.active_discovery import plan, plan_validation
from athenas_zero.induction import read_contract, compile_candidates
from athenas_zero.joint_induction import propose as joint_propose
from athenas_zero.portuguese import _digest


def fixture(strategy='minimax', budget=3, cap=1, terms=1):
    ids='abcdefgh'
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y','z'],
       'max_degree':1,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y','z'),v)),
                  'role':'discovery' if p in 'abcd' else 'validation' if p in 'efg' else 'reserved'}
                 for p,v in zip(ids,product((0,1),repeat=3))],
       'bases':[{'id':'base','predictions':dict.fromkeys(ids,0)}]}
    d={'schema':1,'kind':'active_discovery_design','contract_sha256':_digest(c),
       'strategy':strategy,'max_errors':cap,'costs':{'a':2,'b':1,'c':2,'d':1},'budget':budget}
    t={'schema':1,'design_sha256':_digest(d),'observations':[]}
    return c,d,t


def call(c,d,t):
    return plan(c,_digest(c),d,_digest(d),t,_digest(t))


def finish(c,d,t,table=None,errors=0):
    table=table or dict.fromkeys('abcdefgh',0)
    while True:
        r=call(c,d,t)
        if r['next_observation'] is None:return r
        p=r['next_observation']['point']
        t['observations'].append({'point':p,'observed':table[p]^int(len(t['observations'])<errors)})


def setup_validation(c,d,t,vcap=1,budget=3,guard=True):
    p=finish(c,d,t)['proposal']
    v={'schema':1,'kind':'robust_validation_design','contract_sha256':_digest(c),'proposal_sha256':_digest(p),
       'strategy':'fixed','max_errors':vcap,'budget':budget,'costs':dict.fromkeys('efg',1),
       'outside_patterns':[{'id':'ext','predictions':dict.fromkeys('efg',None)}] if guard else []}
    vt={'schema':1,'design_sha256':_digest(v),'observations':[]}
    return p,v,vt


def validate(c,d,t,p,v,vt):
    args=[]
    for x in (c,d,t,p,v,vt):args.extend((x,_digest(x)))
    return plan_validation(*args)


class ActiveDiscoveryTests(unittest.TestCase):
    def test_initial_full_family_and_no_proposal(self):
        c,d,t=fixture();r=call(c,d,t)
        self.assertEqual(r['candidate_count'],5)
        self.assertIsNone(r['proposal']);self.assertIsNotNone(r['next_observation'])

    def test_zero_budget_freezes_full_family(self):
        c,d,t=fixture(budget=0);r=call(c,d,t)
        self.assertEqual(r['status'],'budget_exhausted')
        self.assertEqual(r['candidate_count'],5)
        self.assertEqual(r['proposal']['pending_discovery_point_ids'],list('abcd'))
        self.assertFalse(r['proposal']['discovery_complete'])

    def test_fixed_tie_break_cost_then_id(self):
        c,d,t=fixture(strategy='fixed')
        self.assertEqual(call(c,d,t)['next_observation']['point'],'b')

    def test_all_histories_direct_hamming(self):
        for strategy in ('fixed','minimax'):
            for cap in (0,1,2):
                c,d,t=fixture(strategy,budget=6,cap=cap)
                fs,pts,bases=read_contract(c,_digest(c))
                family=compile_candidates(fs,pts,bases,{},1,1,'structured')
                def walk(t):
                    r=call(c,d,t)
                    obs={x['point']:x['observed'] for x in t['observations']}
                    expected={x['id']:sum(x['predictions'][p]!=y for p,y in obs.items()) for x in family}
                    self.assertEqual(r['known_discrepancies'],expected)
                    self.assertEqual(r['survivor_ids'],sorted(k for k,v in expected.items() if v<=cap))
                    self.assertLessEqual(r['spent'],d['budget'])
                    if r['next_observation']:
                        p=r['next_observation']['point']
                        for y in (0,1):
                            q=deepcopy(t);q['observations'].append({'point':p,'observed':y});walk(q)
                    else:
                        self.assertEqual([x['id'] for x in r['proposal']['candidates']],r['survivor_ids'])
                walk(t)

    def test_truth_retained_under_one_error(self):
        for strategy in ('fixed','minimax'):
            c,d,t=fixture(strategy,6,1)
            truth='h_'+_digest(dict.fromkeys('abcdefgh',0))
            r=finish(c,d,t,errors=1)
            self.assertIn(truth,r['survivor_ids'])
            self.assertEqual(r['known_discrepancies'][truth],1)

    def test_over_bound_can_eliminate_truth(self):
        c,d,t=fixture(budget=6,cap=1,terms=0)
        r=finish(c,d,t,errors=2)
        self.assertEqual(r['status'],'no_compatible_hypothesis')
        self.assertEqual(r['proposal']['candidates'],[])

    def test_full_discovery_matches_e043(self):
        c,d,t=fixture(budget=6);r=finish(c,d,t,errors=1)
        discovery={'schema':1,'contract_sha256':_digest(c),'observations':t['observations']}
        policy={'schema':1,'kind':'bounded_discovery','contract_sha256':_digest(c),'max_discovery_errors':1}
        prior=joint_propose(c,_digest(c),discovery,_digest(discovery),policy,_digest(policy))
        self.assertTrue(r['discovery_complete'])
        self.assertEqual(r['proposal']['candidates'],prior['proposal']['candidates'])

    def test_wrong_choice_even_repinned(self):
        c,d,t=fixture(strategy='fixed');t['observations'].append({'point':'d','observed':0})
        with self.assertRaises(ValueError):call(c,d,t)

    def test_cross_partition_rejected(self):
        for p in ('e','h'):
            c,d,t=fixture();t['observations'].append({'point':p,'observed':0})
            with self.assertRaises(ValueError):call(c,d,t)

    def test_repeated_observation_rejected(self):
        c,d,t=fixture(budget=6);p=call(c,d,t)['next_observation']['point']
        t['observations']=[{'point':p,'observed':0}]*2
        with self.assertRaises(ValueError):call(c,d,t)

    def test_after_terminal_rejected(self):
        c,d,t=fixture(budget=0);t['observations'].append({'point':'b','observed':0})
        with self.assertRaises(ValueError):call(c,d,t)

    def test_invalid_design_and_pin(self):
        for field,value in [('max_errors',True),('max_errors',3),('budget',-1),
                            ('costs',{'e':1}),('strategy','random'),('schema',True)]:
            c,d,t=fixture();d[field]=value;t['design_sha256']=_digest(d)
            with self.subTest(field=field),self.assertRaises(ValueError):call(c,d,t)
        c,d,t=fixture()
        with self.assertRaises(ValueError):plan(c,_digest(c),d,'0'*64,t,_digest(t))

    def test_determinism_no_mutation(self):
        c,d,t=fixture();before=deepcopy((c,d,t))
        self.assertEqual(call(c,d,t),call(c,d,t));self.assertEqual((c,d,t),before)

    def test_partial_handoff_does_not_move_unobserved_discovery(self):
        c,d,t=fixture(budget=0);p,v,vt=setup_validation(c,d,t)
        q=validate(c,d,t,p,v,vt)
        self.assertFalse(q['discovery_complete'])
        self.assertEqual(q['pending_validation_point_ids'],list('efg'))
        self.assertEqual(q['known_candidate_count'],5)
        self.assertNotIn(q['next_observation']['point'],'abcdh')

    def test_cherry_pick_rejected_with_fresh_pins(self):
        c,d,t=fixture(budget=0);p,v,vt=setup_validation(c,d,t)
        p['candidates'].pop();v['proposal_sha256']=_digest(p);vt['design_sha256']=_digest(v)
        with self.assertRaises(ValueError):validate(c,d,t,p,v,vt)

    def test_proposal_not_available_before_terminal(self):
        c,d,t=fixture();p={'kind':'active_discovery_proposal'}
        with self.assertRaises(ValueError):validate(c,d,t,p,{},{})

    def test_independent_validation_discrepancy_limit(self):
        c,d,t=fixture(budget=6,cap=1,terms=0)
        finish(c,d,t,errors=1);p,v,vt=setup_validation(c,d,t,guard=False)
        truth=p['candidates'][0]['id']
        self.assertEqual(p['candidates'][0]['discovery_discrepancies'],1)
        q=validate(c,d,t,p,v,vt)
        self.assertEqual(q['known_discrepancies'][truth],0)
        vt['observations'].append({'point':'e','observed':1})
        q=validate(c,d,t,p,v,vt);self.assertIn(truth,q['known_survivor_ids'])
        vt['observations'].append({'point':'f','observed':1})
        q=validate(c,d,t,p,v,vt);self.assertNotIn(truth,q['known_survivor_ids'])

    def test_unused_discovery_balance_not_transferred(self):
        c,d,t=fixture(budget=1,cap=2,terms=0);p,v,vt=setup_validation(c,d,t,budget=0)
        q=validate(c,d,t,p,v,vt);self.assertEqual(q['spent'],0)
        self.assertEqual(q['status'],'budget_exhausted');self.assertFalse(q['joint_error_budget_pooled'])

    def test_wildcard_suppresses_consensus_and_singleton(self):
        c,d,t=fixture(budget=0,terms=0);p,v,vt=setup_validation(c,d,t)
        for pnt in 'efg':vt['observations'].append({'point':pnt,'observed':0})
        q=validate(c,d,t,p,v,vt)
        self.assertEqual(q['coverage'],'ambiguous')
        self.assertFalse(q['singleton_under_envelope'])
        self.assertEqual(q['reserved_consensus_predictions'],{'h':None})

    def test_unmodeled_reserved_counterexample(self):
        c,d,t=fixture(budget=6,cap=0,terms=0);p,v,vt=setup_validation(c,d,t,vcap=0,guard=False)
        for pnt in 'efg':vt['observations'].append({'point':pnt,'observed':0})
        q=validate(c,d,t,p,v,vt)
        alternate=dict.fromkeys('abcdefgh',0);alternate['h']=1
        self.assertTrue(q['singleton_under_envelope'])
        self.assertNotIn('h_'+_digest(alternate),q['known_survivor_ids'])
        self.assertFalse(q['hypothesis_truth_verified']);self.assertFalse(q['outside_coverage_verified'])

    def test_flags(self):
        c,d,t=fixture(budget=0);r=call(c,d,t);p,v,vt=setup_validation(c,d,t);q=validate(c,d,t,p,v,vt)
        for z in (r,q):
            for key in ('observations_acquired','policy_chronology_verified','reserved_outcomes_used',
                        'discovery_error_bound_verified','outside_coverage_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
                self.assertIs(z[key],False)

    def test_cli_discovery_and_validation(self):
        c,d,t=fixture(budget=0);p,v,vt=setup_validation(c,d,t)
        with tempfile.TemporaryDirectory() as temp:
            def run(command,objects):
                args=[sys.executable,'-m','athenas_zero',command]
                for name,obj in objects.items():
                    file=Path(temp)/(name+'.json');file.write_text(json.dumps(obj),encoding='utf-8')
                    args += ['--'+name,str(file),'--'+name+'-sha256',_digest(obj)]
                return subprocess.run(args,capture_output=True,text=True,check=False)
            r=run('plan-active-discovery',{'contract':c,'design':d,'transcript':t})
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['proposal'],p)
            q=run('plan-active-discovery-validation',{'contract':c,'discovery-design':d,'discovery-transcript':t,
                   'proposal':p,'design':v,'transcript':vt})
            self.assertEqual(q.returncode,0,q.stderr);self.assertEqual(json.loads(q.stdout)['status'],'request_observation')
            p['candidates'].pop()
            q=run('plan-active-discovery-validation',{'contract':c,'discovery-design':d,'discovery-transcript':t,
                   'proposal':p,'design':v,'transcript':vt})
            self.assertEqual(q.returncode,2)
