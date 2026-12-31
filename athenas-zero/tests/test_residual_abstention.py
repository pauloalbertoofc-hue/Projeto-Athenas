"""E-046 exact residual countermodels, decision boundaries and CLI integrity."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.residual_abstention import assess
from athenas_zero.portuguese import _digest
from athenas_zero.induction import read_contract,compile_candidates


def fixture(terms=0,dcap=0,vcap=0,db=1,vb=2,pattern=None):
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y'],'max_degree':2,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y'),v)),
                  'role':'discovery' if p=='a' else 'validation' if p in 'bc' else 'reserved'}
                 for p,v in zip('abcd',product((0,1),repeat=2))],
       'bases':[{'id':'base','predictions':dict.fromkeys('abcd',0)}]}
    d={'schema':1,'kind':'guarded_discovery_design','contract_sha256':_digest(c),
       'discovery':{'strategy':'fixed','budget':db,'max_errors':dcap,'costs':{'a':1}},
       'validation':{'strategy':'fixed','budget':vb,'max_errors':vcap,'costs':{'b':1,'c':1}},
       'outside_patterns':[{'id':'ext_a','predictions':dict.fromkeys('abc',1) if pattern is None else pattern}]}
    dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
    return c,d,dt


def make(c,d,dt,answers=None,finish_validation=True):
    answers=answers or dict.fromkeys('abc',0)
    while True:
        r=plan(c,_digest(c),d,_digest(d),dt,_digest(dt))
        if not r['next_observation']:break
        p=r['next_observation']['point'];dt['observations'].append({'point':p,'observed':answers[p]})
    prop=r['proposal'];vt={'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]}
    if finish_validation:
        while True:
            q=plan_validation(c,_digest(c),d,_digest(d),dt,_digest(dt),prop,_digest(prop),vt,_digest(vt))
            if not q['next_observation']:break
            p=q['next_observation']['point'];vt['observations'].append({'point':p,'observed':answers[p]})
    return prop,vt


def policy(d,mode='residual_guarded'):
    return {'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':_digest(d),'mode':mode}


def run(c,d,dt,prop,vt,mode='residual_guarded',pol=None):
    args=[]
    for x in (c,d,dt,prop,vt,pol or policy(d,mode)):args.extend((x,_digest(x)))
    return assess(*args)


class ResidualAbstentionTests(unittest.TestCase):
    def test_countermodel_reserved_bit(self):
        c,d,dt=fixture();p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        self.assertEqual(r['envelope_coverage'],'known_only');self.assertTrue(r['envelope_singleton'])
        self.assertEqual(r['compatible_table_count'],2);self.assertEqual(r['internal_compatible_count'],1)
        self.assertEqual(r['residual_compatible_count'],1)
        self.assertEqual(r['residual_witness'],{'a':0,'b':0,'c':0,'d':1})
        self.assertEqual(r['reserved_consensus_over_boolean_universe'],{'d':None})
        self.assertEqual(r['decision'],'abstain')

    def test_envelope_baselines_accept_counterexample(self):
        c,d,dt=fixture();p,v=make(c,d,dt)
        for mode in ('envelope_only','complete_envelope'):
            r=run(c,d,dt,p,v,mode);self.assertTrue(r['conditional_membership_accepted_by_rule'])
            self.assertEqual(r['decision'],'baseline_envelope_accept');self.assertFalse(r['scientific_acceptance'])

    def test_positive_closed_finite_membership_without_singleton(self):
        c,d,dt=fixture(terms=2);p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        self.assertEqual(r['compatible_table_count'],2)
        self.assertEqual(r['internal_compatible_count'],2)
        self.assertFalse(r['envelope_singleton']);self.assertIsNone(r['residual_witness'])
        self.assertEqual(r['decision'],'conditional_membership_supported')
        self.assertFalse(r['hypothesis_truth_verified']);self.assertFalse(r['scientific_acceptance'])

    def test_declared_pattern_covers_residual_but_guard_blocks(self):
        c,d,dt=fixture(pattern=dict.fromkeys('abc',0));p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        self.assertEqual(r['declared_external_compatible_count'],1)
        self.assertEqual(r['residual_compatible_count'],0)
        self.assertEqual(r['envelope_coverage'],'ambiguous');self.assertEqual(r['decision'],'abstain')

    def test_pattern_overlap_counted_once(self):
        c,d,dt=fixture(pattern=dict.fromkeys('abc',None))
        d['outside_patterns'].append({'id':'ext_b','predictions':dict.fromkeys('abc',None)})
        dt['design_sha256']=_digest(d);p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        self.assertEqual(r['compatible_table_count'],2);self.assertEqual(r['declared_external_compatible_count'],1)

    def test_outside_only_abstains(self):
        c,d,dt=fixture();p,v=make(c,d,dt,dict.fromkeys('abc',1));r=run(c,d,dt,p,v)
        self.assertEqual(r['envelope_coverage'],'outside_only');self.assertEqual(r['internal_compatible_count'],0)
        self.assertEqual(r['declared_external_compatible_count'],2);self.assertEqual(r['decision'],'abstain')

    def test_inconsistent_envelope_still_residual_exists(self):
        c,d,dt=fixture(pattern=dict.fromkeys('abc',0));p,v=make(c,d,dt,dict.fromkeys('abc',1));r=run(c,d,dt,p,v)
        self.assertEqual(r['envelope_coverage'],'inconsistent');self.assertGreater(r['residual_compatible_count'],0)
        self.assertEqual(r['decision'],'abstain')

    def test_unobserved_points_are_free_not_fabricated(self):
        c,d,dt=fixture(db=0,vb=0);p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        self.assertEqual(r['universe_table_count'],16);self.assertEqual(r['compatible_table_count'],16)
        self.assertEqual(r['internal_compatible_count'],1)
        self.assertEqual(r['declared_external_compatible_count'],2);self.assertEqual(r['residual_compatible_count'],13)

    def test_wait_for_planned_validation(self):
        c,d,dt=fixture(terms=2);p,v=make(c,d,dt,finish_validation=False)
        for mode in ('envelope_only','complete_envelope','residual_guarded'):
            r=run(c,d,dt,p,v,mode);self.assertEqual(r['decision'],'await_observation')
            self.assertFalse(r['conditional_membership_accepted_by_rule'])

    def test_incomplete_baseline_refused_by_complete_rule(self):
        c,d,dt=fixture(vb=0);p,v=make(c,d,dt)
        self.assertTrue(run(c,d,dt,p,v,'envelope_only')['conditional_membership_accepted_by_rule'])
        self.assertFalse(run(c,d,dt,p,v,'complete_envelope')['conditional_membership_accepted_by_rule'])

    def test_separate_error_limits_exact_counts(self):
        c,d,dt=fixture(dcap=1,vcap=0);p,v=make(c,d,dt)
        r=run(c,d,dt,p,v)
        self.assertEqual(r['compatible_table_count'],4) # a may flip; b,c fixed; d free
        self.assertEqual(r['residual_compatible_count'],3)
        self.assertEqual(r['outside_family_compatible_count'],3)

    def test_declared_cota_not_certified_overbound(self):
        c,d,dt=fixture(terms=2);p,v=make(c,d,dt);r=run(c,d,dt,p,v)
        # A real table differing on observed a violates e_D=0 and can
        # be outside the grammar despite a conditional membership acceptance.
        outside={'a':1,'b':0,'c':0,'d':0}
        fs,points,bases=read_contract(c,_digest(c))
        family=compile_candidates(fs,points,bases,{},2,2,'structured')
        self.assertNotIn(outside,[x['predictions'] for x in family])
        self.assertEqual(outside['a']^dt['observations'][0]['observed'],1)
        self.assertTrue(r['conditional_membership_accepted_by_rule'])
        self.assertFalse(r['discovery_error_bound_verified']);self.assertFalse(r['hypothesis_truth_verified'])

    def test_all_small_histories_partition_direct(self):
        for cap in (0,1):
            for bits in product((0,1),repeat=3):
                c,d,dt=fixture(dcap=cap,vcap=cap,pattern={'a':None,'b':1,'c':0})
                p,v=make(c,d,dt,dict(zip('abc',bits)));r=run(c,d,dt,p,v)
                obs={o['point']:o['observed'] for o in dt['observations']+v['observations']}
                k=e=u=0
                for values in product((0,1),repeat=4):
                    t=dict(zip('abcd',values))
                    if any(sum(t[x]!=obs[x] for x in role if x in obs)>cap for role in ('a','bc')):continue
                    if not any(values):k+=1
                    elif t['b']==1 and t['c']==0:e+=1
                    else:u+=1
                self.assertEqual((r['internal_compatible_count'],r['declared_external_compatible_count'],r['residual_compatible_count']),(k,e,u))

    def test_policy_pin_rejected(self):
        c,d,dt=fixture();p,v=make(c,d,dt);pol=policy(d)
        args=[]
        for x in (c,d,dt,p,v):args.extend((x,_digest(x)))
        with self.assertRaises(ValueError):assess(*args,pol,'0'*64)
        pol['joint_design_sha256']='0'*64
        with self.assertRaises(ValueError):run(c,d,dt,p,v,pol=pol)

    def test_policy_schema_mode_rejected(self):
        c,d,dt=fixture();p,v=make(c,d,dt)
        for key,val in [('schema',True),('mode','tune_after_test'),('kind','wrong')]:
            pol=policy(d);pol[key]=val
            with self.assertRaises(ValueError):run(c,d,dt,p,v,pol=pol)

    def test_repinned_proposal_tampering_rejected(self):
        c,d,dt=fixture();p,v=make(c,d,dt);p['candidates']=[]
        with self.assertRaises(ValueError):run(c,d,dt,p,v)

    def test_reserved_outcome_cannot_be_supplied(self):
        c,d,dt=fixture();p,v=make(c,d,dt)
        v['observations'].append({'point':'d','observed':1})
        with self.assertRaises(ValueError):run(c,d,dt,p,v)

    def test_no_mutation_and_no_truth_flags(self):
        c,d,dt=fixture();p,v=make(c,d,dt);pol=policy(d);before=deepcopy((c,d,dt,p,v,pol))
        r=run(c,d,dt,p,v,pol=pol);self.assertEqual(r,run(c,d,dt,p,v,pol=pol))
        self.assertEqual(before,(c,d,dt,p,v,pol))
        for f in ('scientific_acceptance','unknown_probability_estimated','outside_coverage_verified','observations_acquired',
                  'policy_chronology_verified','validation_independence_verified','reserved_outcomes_used','new_hypothesis_promoted'):
            self.assertIs(r[f],False)

    def test_cli_abstain_and_positive(self):
        with tempfile.TemporaryDirectory() as tmp:
            for terms,expected in ((0,4),(2,0)):
                c,d,dt=fixture(terms=terms);p,v=make(c,d,dt)
                objs={'contract':c,'design':d,'discovery-transcript':dt,'proposal':p,'transcript':v,'policy':policy(d)}
                args=[sys.executable,'-m','athenas_zero','assess-residual-abstention']
                for name,obj in objs.items():
                    f=Path(tmp)/(name+'.json');f.write_text(json.dumps(obj),encoding='utf-8');args+=['--'+name,str(f),'--'+name+'-sha256',_digest(obj)]
                q=subprocess.run(args,capture_output=True,text=True,check=False)
                self.assertEqual(q.returncode,expected,q.stderr)
                self.assertEqual(json.loads(q.stdout)['scientific_acceptance'],False)
