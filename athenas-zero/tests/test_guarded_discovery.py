"""E-045 prospectively fixed joint envelope and identity-preserving handoff."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from athenas_zero.guarded_discovery import plan, plan_validation
from athenas_zero.portuguese import _digest


def fixture(dcap=0,vcap=0,db=3,vb=3,strategy='fixed',terms=0, patterns=None):
    ids='abcdefgh'
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y','z'],'max_degree':1,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y','z'),v)),
                  'role':'discovery' if p in 'abc' else 'validation' if p in 'def' else 'reserved'}
                 for p,v in zip(ids,product((0,1),repeat=3))],
       'bases':[{'id':'base','predictions':dict.fromkeys(ids,0)}]}
    if patterns is None:patterns=[{'id':'ext_a','predictions':dict.fromkeys('abcdef',1)}]
    d={'schema':1,'kind':'guarded_discovery_design','contract_sha256':_digest(c),
       'discovery':{'strategy':strategy,'budget':db,'costs':dict.fromkeys('abc',1),'max_errors':dcap},
       'validation':{'strategy':strategy,'budget':vb,'costs':dict.fromkeys('def',1),'max_errors':vcap},
       'outside_patterns':patterns}
    t={'schema':1,'design_sha256':_digest(d),'observations':[]}
    return c,d,t


def call(c,d,t):
    return plan(c,_digest(c),d,_digest(d),t,_digest(t))


def finish(c,d,t,y=0,errors=0):
    while True:
        r=call(c,d,t)
        if r['next_observation'] is None:return r
        p=r['next_observation']['point']
        t['observations'].append({'point':p,'observed':y^int(len(t['observations'])<errors)})


def setup(c,d,t,y=0,errors=0):
    r=finish(c,d,t,y,errors)
    return r['proposal'],{'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]}


def validate(c,d,t,p,vt):
    args=[]
    for x in (c,d,t,p,vt):args.extend((x,_digest(x)))
    return plan_validation(*args)


def finish_v(c,d,t,p,vt,y=0,errors=0):
    while True:
        r=validate(c,d,t,p,vt)
        if not r['next_observation']:return r
        point=r['next_observation']['point']
        vt['observations'].append({'point':point,'observed':y^int(len(vt['observations'])<errors)})


class GuardedDiscoveryTests(unittest.TestCase):
    def test_initial_envelope_and_no_proposal(self):
        c,d,t=fixture();q=call(c,d,t)
        self.assertEqual(q['coverage'],'ambiguous');self.assertIsNone(q['proposal'])
        self.assertIsNone(q['validation_binding']);self.assertEqual(q['outside_survivor_ids'],['ext_a'])

    def test_external_excluded_in_discovery_never_recreated(self):
        c,d,t=fixture(vcap=2);p,vt=setup(c,d,t)
        self.assertEqual(p['outside_survivors'],[])
        q=validate(c,d,t,p,vt)
        self.assertEqual(q['outside_excluded_in_discovery'],['ext_a'])
        self.assertEqual(q['outside_survivor_ids'],[])
        self.assertEqual(q['outside_discovery_discrepancies'],{'ext_a':3})
        self.assertEqual(q['outside_discrepancies'],{})

    def test_external_retained_after_internal_refuted(self):
        c,d,t=fixture();p,vt=setup(c,d,t,y=1)
        self.assertEqual(p['candidates'],[])
        q=finish_v(c,d,t,p,vt,y=1)
        self.assertEqual(q['coverage'],'outside_only');self.assertEqual(q['outside_survivor_ids'],['ext_a'])
        self.assertEqual(len(vt['observations']),3)
        self.assertFalse(q['hypothesis_truth_verified'])

    def test_identity_not_phasewise_union(self):
        a={'id':'ext_a','predictions':{**dict.fromkeys('abc',0),**dict.fromkeys('def',1)}}
        b={'id':'ext_b','predictions':{**dict.fromkeys('abc',1),**dict.fromkeys('def',0)}}
        c,d,t=fixture(patterns=[a,b]);p,vt=setup(c,d,t,y=0)
        self.assertEqual([x['id'] for x in p['outside_survivors']],['ext_a'])
        q=finish_v(c,d,t,p,vt,y=0);self.assertEqual(q['outside_survivor_ids'],[])
        self.assertEqual(q['coverage'],'known_only')

    def test_declared_truth_survives_one_per_phase(self):
        c,d,t=fixture(dcap=1,vcap=1);p,vt=setup(c,d,t,y=1,errors=1)
        self.assertEqual(p['outside_survivors'],[{'id':'ext_a','discovery_discrepancies':1}])
        q=finish_v(c,d,t,p,vt,y=1,errors=1)
        self.assertEqual(q['outside_survivor_ids'],['ext_a'])
        self.assertEqual(q['outside_discrepancies'],{'ext_a':1})

    def test_known_truth_survives_one_per_phase(self):
        c,d,t=fixture(dcap=1,vcap=1);p,vt=setup(c,d,t,errors=1)
        q=finish_v(c,d,t,p,vt,errors=1)
        h=p['candidates'][0]['id'];self.assertEqual(q['known_survivor_ids'],[h])
        self.assertEqual(q['known_discrepancies'][h],1)
        self.assertEqual(q['discovery_discrepancies'][h],1)

    def test_no_tolerance_transfer(self):
        c,d,t=fixture(dcap=2,vcap=0);p,vt=setup(c,d,t,y=0)
        q=finish_v(c,d,t,p,vt,y=0,errors=1)
        self.assertEqual(q['known_survivor_ids'],[])
        self.assertFalse(q['joint_error_budget_pooled'])

    def test_no_unused_budget_transfer(self):
        c,d,t=fixture(db=8,vb=0);p,vt=setup(c,d,t)
        q=validate(c,d,t,p,vt)
        self.assertEqual(q['discovery_balance'],5)
        self.assertEqual(q['spent'],0);self.assertEqual(q['status'],'budget_exhausted')

    def test_wildcard_preserves_mixed_no_consensus(self):
        c,d,t=fixture(patterns=[{'id':'ext_wild','predictions':dict.fromkeys('abcdef',None)}])
        p,vt=setup(c,d,t);q=finish_v(c,d,t,p,vt)
        self.assertEqual(q['coverage'],'ambiguous')
        self.assertEqual(q['reserved_consensus_predictions'],{'g':None,'h':None})
        self.assertFalse(q['unique_supported_conditionally'])

    def test_unmodeled_reserved_counterexample(self):
        c,d,t=fixture();p,vt=setup(c,d,t);q=finish_v(c,d,t,p,vt)
        self.assertTrue(q['unique_supported_conditionally'])
        alternate=dict.fromkeys('abcdefgh',0);alternate['g']=1
        self.assertNotIn('h_'+_digest(alternate),q['known_survivor_ids'])
        self.assertFalse(q['outside_coverage_verified'])
        self.assertFalse(q['hypothesis_truth_verified'])

    def test_partial_discovery_not_complete_claim(self):
        c,d,t=fixture(db=1);p,vt=setup(c,d,t)
        q=finish_v(c,d,t,p,vt)
        self.assertTrue(q['singleton_under_envelope']);self.assertFalse(q['unique_supported_conditionally'])
        self.assertFalse(q['discovery_complete'])

    def test_empty_state_terminal(self):
        c,d,t=fixture(patterns=[{'id':'ext_a','predictions':dict.fromkeys('abcdef',0)}])
        p,vt=setup(c,d,t,y=1);q=validate(c,d,t,p,vt)
        self.assertEqual(q['coverage'],'inconsistent')
        self.assertEqual(q['status'],'no_compatible_alternative');self.assertIsNone(q['next_observation'])

    def test_pin_and_cross_partition(self):
        c,d,t=fixture()
        with self.assertRaises(ValueError):plan(c,_digest(c),d,'0'*64,t,_digest(t))
        for point in ('d','g','b'):
            x=deepcopy(t);x['observations']=[{'point':point,'observed':0}]
            with self.assertRaises(ValueError):call(c,d,x)

    def test_validation_binding_rejects_plain_design_pin(self):
        c,d,t=fixture();p,vt=setup(c,d,t)
        vt['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):validate(c,d,t,p,vt)

    def test_repin_cherry_pick_external_rejected(self):
        c,d,t=fixture(db=0);p,vt=setup(c,d,t)
        p['outside_survivors']=[]
        with self.assertRaises(ValueError):validate(c,d,t,p,vt)

    def test_repin_candidate_and_discrepancies_rejected(self):
        c,d,t=fixture(db=0);p,vt=setup(c,d,t)
        for key in ('candidates','outside_survivors'):
            x=deepcopy(p);x[key][0]['discovery_discrepancies']=1
            with self.assertRaises(ValueError):validate(c,d,t,x,vt)

    def test_change_validation_guard_rejected_after_discovery(self):
        c,d,t=fixture();p,vt=setup(c,d,t)
        d['outside_patterns'][0]['predictions']['d']=0
        t['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):validate(c,d,t,p,vt)

    def test_schema_invalid_design(self):
        for key,value in [('outside_patterns',[]),('outside_patterns',[{'id':'bad','predictions':dict.fromkeys('abcdef',0)}]),
                          ('outside_patterns',[{'id':'ext_a','predictions':dict.fromkeys('abcdefg',0)}]),
                          ('outside_patterns',[{'id':'ext_a','predictions':dict.fromkeys('abcdef',True)}]),
                          ('validation',{'strategy':'fixed','budget':41,'costs':dict.fromkeys('def',1),'max_errors':0})]:
            c,d,t=fixture();d[key]=value;t['design_sha256']=_digest(d)
            with self.subTest(key=key),self.assertRaises(ValueError):call(c,d,t)

    def test_external_ids_unique(self):
        c,d,t=fixture();d['outside_patterns']*=2;t['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):call(c,d,t)

    def test_every_small_history_against_direct_distance(self):
        for strategy in ('fixed','minimax'):
            c,d,t=fixture(dcap=1,strategy=strategy,terms=1)
            table=d['outside_patterns'][0]['predictions']
            def walk(t):
                q=call(c,d,t)
                dist=sum(table[o['point']]!=o['observed'] for o in t['observations'])
                self.assertEqual(q['outside_discrepancies'],{'ext_a':dist})
                self.assertEqual(q['outside_survivor_ids'],['ext_a'] if dist<=1 else [])
                for branch in q['next_observation']['branches'] if q['next_observation'] else []:
                    p=q['next_observation']['point'];x=deepcopy(t)
                    x['observations'].append({'point':p,'observed':branch['observed']})
                    walk(x)
            walk(t)

    def test_determinism_and_flags(self):
        c,d,t=fixture();before=deepcopy((c,d,t))
        self.assertEqual(call(c,d,t),call(c,d,t));self.assertEqual(before,(c,d,t))
        p,vt=setup(c,d,t);q=validate(c,d,t,p,vt)
        for field in ('observations_acquired','policy_chronology_verified','validation_independence_verified',
                      'discovery_error_bound_verified','validation_error_bound_verified','outside_coverage_verified',
                      'reserved_outcomes_used','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(q[field],False)

    def test_cli_workflow(self):
        c,d,t=fixture(db=0);p,vt=setup(c,d,t)
        with tempfile.TemporaryDirectory() as tmp:
            def run(cmd,objs):
                args=[sys.executable,'-m','athenas_zero',cmd]
                for name,obj in objs.items():
                    f=Path(tmp)/(name+'.json');f.write_text(json.dumps(obj),encoding='utf-8')
                    args+=['--'+name,str(f),'--'+name+'-sha256',_digest(obj)]
                return subprocess.run(args,capture_output=True,text=True,check=False)
            q=run('plan-guarded-discovery',{'contract':c,'design':d,'transcript':t})
            self.assertEqual(q.returncode,0,q.stderr);self.assertEqual(json.loads(q.stdout)['proposal'],p)
            args={'contract':c,'design':d,'discovery-transcript':t,'proposal':p,'transcript':vt}
            q=run('plan-guarded-discovery-validation',args)
            self.assertEqual(q.returncode,0,q.stderr)
            args['proposal']['outside_survivors']=[]
            self.assertEqual(run('plan-guarded-discovery-validation',args).returncode,2)
