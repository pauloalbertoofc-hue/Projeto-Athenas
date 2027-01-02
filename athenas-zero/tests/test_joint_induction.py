"""E-043 proposal completeness, disjoint discrepancy budgets, replay and CLI."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from itertools import product
from pathlib import Path

from athenas_zero.induction import propose as exact_propose
from athenas_zero.joint_induction import propose,plan
from athenas_zero.robust_validation import plan as prior_plan
from athenas_zero.portuguese import _digest


def fixture(dcap=1,vcap=1,derr=0,budget=5,terms=0,patterns='opposite',strategy='fixed'):
    ids='abcdefgh'
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y','z'],'max_degree':1,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y','z'),v)),'role':'discovery' if p in 'ab' else 'reserved' if p in 'gh' else 'validation'}
                 for p,v in zip(ids,product((0,1),repeat=3))],
       'bases':[{'id':'base','predictions':dict.fromkeys(ids,0)}]}
    d={'schema':1,'contract_sha256':_digest(c),'observations':[{'point':p,'observed':int(i<derr)} for i,p in enumerate('ab')]}
    policy={'schema':1,'kind':'bounded_discovery','contract_sha256':_digest(c),'max_discovery_errors':dcap}
    r=propose(c,_digest(c),d,_digest(d),policy,_digest(policy))
    costs={'c':1,'d':1,'e':2,'f':1}
    ext=[] if patterns=='none' else [{'id':'ext','predictions':dict.fromkeys(costs,None if patterns=='wild' else 1)}]
    design={'schema':1,'kind':'robust_validation_design','contract_sha256':_digest(c),'proposal_sha256':r['proposal_sha256'],
            'strategy':strategy,'budget':budget,'costs':costs,'max_errors':vcap,'outside_patterns':ext}
    t={'schema':1,'design_sha256':_digest(design),'observations':[]}
    return {'contract':c,'discovery':d,'discovery_policy':policy,'proposal':r['proposal'],'design':design,'transcript':t}


def bind(o):
    o['design']['proposal_sha256']=_digest(o['proposal']);o['transcript']['design_sha256']=_digest(o['design'])


def invoke(o,fn=plan,pins=None,proposal_only=False):
    args=[];pins=pins or {}
    keys=('contract','discovery','discovery_policy') if proposal_only else (
        'contract','discovery','proposal','design','transcript') if fn==prior_plan else (
        'contract','discovery','discovery_policy','proposal','design','transcript')
    for k in keys:args.extend((o[k],pins.get(k,_digest(o[k]))))
    return fn(*args)


def add(o,y,fn=plan):
    q=invoke(o,fn);o['transcript']['observations'].append({'point':q['next_observation']['point'],'observed':y})
    return q


class JointInductionTests(unittest.TestCase):
    def test_no_discovery_error_baseline_equivalence(self):
        for errors in (0,1,2):
            o=fixture(dcap=0,derr=errors,terms=1)
            c,d=o['contract'],o['discovery'];r=exact_propose(c,_digest(c),d,_digest(d))
            actual=o['proposal']['candidates']
            self.assertEqual([{k:v for k,v in row.items() if k!='discovery_discrepancies'} for row in actual],r['proposal']['candidates'])
            self.assertTrue(all(row['discovery_discrepancies']==0 for row in actual))

    def test_one_discovery_error_retained(self):
        o=fixture(derr=1);r=invoke(o,propose,proposal_only=True)
        self.assertEqual(r['candidate_count'],1);self.assertEqual(r['proposal']['candidates'][0]['discovery_discrepancies'],1)
        self.assertEqual(r['discovery_discrepancy_histogram'],{'0':0,'1':1})

    def test_enumerate_all_not_only_minimum(self):
        o=fixture(terms=1,derr=1);r=invoke(o,propose,proposal_only=True)
        self.assertEqual(r['grammar_candidate_count'],5)
        self.assertGreater(r['candidate_count'],1)
        self.assertEqual(r['excluded_by_discovery_count'],r['grammar_candidate_count']-r['candidate_count'])
        self.assertEqual(sum(r['discovery_discrepancy_histogram'].values()),r['candidate_count'])
        self.assertTrue(all(c['discovery_discrepancies']<=1 for c in r['proposal']['candidates']))

    def test_two_discovery_errors_not_saved_by_unused_validation(self):
        o=fixture(derr=2,vcap=2)
        self.assertEqual(o['proposal']['candidates'],[])
        q=invoke(o);self.assertEqual(q['known_candidate_count'],0);self.assertEqual(q['coverage'],'outside_only')
        self.assertEqual(q['status'],'request_observation')

    def test_discovery_cap_two(self):
        o=fixture(dcap=2,derr=2);self.assertEqual(o['proposal']['candidates'][0]['discovery_discrepancies'],2)

    def test_one_error_each_separate_bound(self):
        o=fixture(derr=1);truth=o['proposal']['candidates'][0]['id'];add(o,1)
        q=invoke(o);self.assertIn(truth,q['known_survivor_ids'])
        self.assertEqual(q['discovery_discrepancies'],{truth:1});self.assertEqual(q['validation_discrepancies'],{truth:1})
        add(o,0);self.assertIn(truth,invoke(o)['known_survivor_ids'])

    def test_two_validation_errors_not_saved_by_unused_discovery(self):
        o=fixture(dcap=2,vcap=1);truth=o['proposal']['candidates'][0]['id'];add(o,1);add(o,1)
        q=invoke(o);self.assertNotIn(truth,q['known_survivor_ids']);self.assertEqual(q['discovery_discrepancies'][truth],0)
        self.assertEqual(q['validation_discrepancies'][truth],2)

    def test_discovery_only_ablation(self):
        o=fixture(derr=1,vcap=0);add(o,1)
        self.assertEqual(invoke(o)['known_survivor_count'],0)

    def test_wildcard_no_consensus(self):
        o=fixture(derr=1,budget=40,patterns='wild');add(o,1)
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertEqual(q['coverage'],'ambiguous');self.assertFalse(q['unique_supported_conditionally'])
        self.assertTrue(all(v is None for v in q['reserved_consensus_predictions'].values()))

    def test_complete_guard_only_conditional(self):
        o=fixture(derr=1,budget=40);add(o,1)
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertTrue(q['unique_supported_conditionally']);self.assertFalse(q['hypothesis_truth_verified'])

    def test_closed_not_guard(self):
        o=fixture(budget=40,patterns='none')
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertTrue(q['singleton_under_envelope']);self.assertFalse(q['guarded_singleton_under_envelope'])

    def test_zero_validation_budget(self):
        q=invoke(fixture(budget=0,derr=1))
        self.assertEqual(q['spent'],0);self.assertEqual(q['status'],'budget_exhausted')
        self.assertFalse(q['validation_complete']);self.assertFalse(q['unique_supported_conditionally'])

    def test_determinism_and_no_mutation(self):
        o=fixture(derr=1,terms=1,strategy='minimax');before=deepcopy(o)
        self.assertEqual(invoke(o),invoke(o));self.assertEqual(o,before)

    def test_zero_discovery_cap_matches_e042_trajectory(self):
        o=fixture(dcap=0,terms=1,strategy='minimax');x=deepcopy(o);c,d=o['contract'],o['discovery']
        x['proposal']=exact_propose(c,_digest(c),d,_digest(d))['proposal'];bind(x)
        while True:
            q=invoke(o);eq=invoke(x,prior_plan)
            for k in ('known_survivor_ids','outside_survivor_ids','coverage','next_observation','minimax_worst_terminal_score','spent'):
                self.assertEqual(q[k],eq[k])
            if q['next_observation'] is None:break
            add(o,0);add(x,0,prior_plan)

    def test_flags(self):
        o=fixture();r=invoke(o,propose,proposal_only=True);q=invoke(o)
        for k in ('validation_outcomes_used','reserved_outcomes_used','discovery_error_bound_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(r[k],False)
        for k in ('reserved_outcomes_used','observations_acquired','policy_chronology_verified','validation_independence_verified',
                  'discovery_error_bound_verified','validation_error_bound_verified','joint_error_budget_pooled','outside_coverage_verified',
                  'hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(q[k],False)

    def test_changed_policy_rejected_even_repinned(self):
        o=fixture();o['discovery_policy']['max_discovery_errors']=2
        with self.assertRaises(ValueError):invoke(o)

    def test_cherry_pick_rejected_even_repinned(self):
        o=fixture(terms=1);o['proposal']['candidates'].pop();bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_altered_discrepancy_rejected_even_repinned(self):
        o=fixture(derr=1);o['proposal']['candidates'][0]['discovery_discrepancies']=0;bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_altered_reserved_prediction_rejected_even_repinned(self):
        o=fixture();o['proposal']['candidates'][0]['predictions']['g']^=1;bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_altered_grammar_count_rejected(self):
        o=fixture();o['proposal']['grammar_candidate_count']+=1;bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_exact_proposal_not_accepted(self):
        o=fixture();c,d=o['contract'],o['discovery'];o['proposal']=exact_propose(c,_digest(c),d,_digest(d))['proposal'];bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_prior_api_rejects_joint_proposal(self):
        with self.assertRaises(ValueError):invoke(fixture(),prior_plan)

    def test_pin_rejection(self):
        for key in ('contract','discovery','discovery_policy','proposal','design','transcript'):
            with self.subTest(key=key),self.assertRaises(ValueError):invoke(fixture(),pins={key:'0'*64})

    def test_invalid_policy(self):
        for key,v in [('schema',True),('kind','wrong'),('contract_sha256','0'*64),('max_discovery_errors',True),
                      ('max_discovery_errors',-1),('max_discovery_errors',3),('extra',1)]:
            o=fixture();o['discovery_policy'][key]=v
            with self.subTest(key=key,v=v),self.assertRaises(ValueError):invoke(o,propose,proposal_only=True)

    def test_invalid_discovery_transcript(self):
        for obs in ([{'point':'a','observed':0}],[{'point':'a','observed':0},{'point':'c','observed':0}],
                    [{'point':'a','observed':0},{'point':'a','observed':1}],
                    [{'point':'a','observed':True},{'point':'b','observed':0}]):
            o=fixture();o['discovery']['observations']=obs
            with self.subTest(obs=obs),self.assertRaises(ValueError):invoke(o,propose,proposal_only=True)

    def test_validation_replay_rejects_wrong_point(self):
        for p in ('a','d','g','unknown'):
            o=fixture();o['transcript']['observations']=[{'point':p,'observed':0}]
            with self.subTest(p=p),self.assertRaises(ValueError):invoke(o)

    def test_repeat_and_budget_rejected(self):
        o=fixture(budget=1);add(o,0)
        for p in ('c','d'):
            o['transcript']['observations'][1:]=[{'point':p,'observed':0}]
            with self.subTest(p=p),self.assertRaises(ValueError):invoke(o)

    def test_validation_design_mutation_changes_binding(self):
        o=fixture();add(o,0);o['design']['max_errors']=2
        with self.assertRaises(ValueError):invoke(o)


class JointCliTests(unittest.TestCase):
    def call(self,o,proposal_only=False,bad_pin=None):
        root=Path(__file__).resolve().parents[1]
        keys=('contract','discovery','discovery_policy') if proposal_only else tuple(o)
        with tempfile.TemporaryDirectory() as folder:
            args=[sys.executable,'-m','athenas_zero','propose-robust-correction' if proposal_only else 'plan-joint-robust-validation']
            for k in keys:
                obj=o[k];p=Path(folder)/(k+'.json');p.write_text(json.dumps(obj))
                flag=k.replace('_','-')
                args.extend(('--'+flag,str(p),'--'+flag+'-sha256','0'*64 if k==bad_pin else _digest(obj)))
            return subprocess.run(args,env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)

    def test_proposal_ready(self):
        r=self.call(fixture(derr=1),True);self.assertEqual(r.returncode,0)
        q=json.loads(r.stdout);self.assertEqual(q['version'],'0.2.38');self.assertEqual(q['candidate_count'],1)

    def test_proposal_empty(self):
        r=self.call(fixture(derr=2),True);self.assertEqual(r.returncode,4)

    def test_plan_request(self):
        r=self.call(fixture(derr=1));self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['status'],'request_observation')

    def test_plan_partial(self):
        r=self.call(fixture(budget=0));self.assertEqual(r.returncode,4)

    def test_plan_complete(self):
        o=fixture(budget=40)
        while invoke(o)['next_observation'] is not None:add(o,0)
        self.assertEqual(self.call(o).returncode,0)

    def test_pin_rejection(self):
        r=self.call(fixture(),bad_pin='discovery_policy');self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

    def test_replay_rejection(self):
        o=fixture();o['transcript']['observations']=[{'point':'d','observed':0}]
        r=self.call(o);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')


if __name__=='__main__':unittest.main()
