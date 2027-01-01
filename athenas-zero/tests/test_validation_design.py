"""E-041: exact decision quality, replay integrity, budget and CLI."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from itertools import product
from pathlib import Path

from athenas_zero.induction import propose
from athenas_zero.portuguese import _digest
from athenas_zero.validation_design import plan, _Planner, STRATEGIES


def fixture(budget=2,strategy='minimax',terms=1):
    ids='abcdefgh'
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y','z'],'max_degree':1,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y','z'),v)),'role':'discovery' if p=='a' else 'reserved' if p in 'gh' else 'validation'}
                 for p,v in zip(ids,product((0,1),repeat=3))],
       'bases':[{'id':'base','predictions':dict.fromkeys(ids,0)}]}
    d={'schema':1,'contract_sha256':_digest(c),'observations':[{'point':'a','observed':0}]}
    r=propose(c,_digest(c),d,_digest(d))
    design={'schema':1,'kind':'budgeted_validation_design','contract_sha256':_digest(c),'proposal_sha256':r['proposal_sha256'],
            'strategy':strategy,'budget':budget,'costs':{'b':1,'c':1,'d':2,'e':1,'f':2}}
    t={'schema':1,'design_sha256':_digest(design),'observations':[]}
    return {'contract':c,'discovery':d,'proposal':r['proposal'],'design':design,'transcript':t}


def binding(o):
    o['transcript']['design_sha256']=_digest(o['design'])


def invoke(o,pins=None):
    pins=pins or {}
    args=[]
    for k in ('contract','discovery','proposal','design','transcript'):
        args.extend((o[k],pins.get(k,_digest(o[k]))))
    return plan(*args)


def step(o,y):
    result=invoke(o)
    o['transcript']['observations'].append({'point':result['next_observation']['point'],'observed':y})
    return result


class ValidationDesignTests(unittest.TestCase):
    def test_fixed_cheapest_then_id(self):
        o=fixture(strategy='fixed')
        self.assertEqual(step(o,0)['next_observation']['point'],'b')
        self.assertEqual(step(o,0)['next_observation']['point'],'c')
        q=invoke(o);self.assertEqual(q['status'],'budget_exhausted');self.assertEqual(q['spent'],2)

    def test_minimax_strict_lookahead_advantage(self):
        rows=((0,0,0,0),(0,0,0,1),(0,0,1,0),(0,1,0,1),(1,0,1,0))
        p=_Planner([{'predictions':dict(zip('abcd',r))} for r in rows],{'a':1,'b':2,'c':2,'d':2})
        state,remaining=p.full,p.remaining
        g=p.choose(state,remaining,3,'greedy');m=p.choose(state,remaining,3,'minimax')
        self.assertEqual((p.ids[g],p.ids[m]),('c','d'))
        self.assertEqual(p.future(state,remaining,3,g),3)
        self.assertEqual(p.optimum(state,remaining,3),2)

    def test_deterministic_and_nonmutating(self):
        o=fixture();before=deepcopy(o);self.assertEqual(invoke(o),invoke(o));self.assertEqual(o,before)

    def test_preserves_truth_all_strategies(self):
        for strategy in STRATEGIES:
            with self.subTest(strategy=strategy):
                o=fixture(strategy=strategy);truth=o['proposal']['candidates'][0]
                while (q:=invoke(o))['next_observation'] is not None:
                    step(o,truth['predictions'][q['next_observation']['point']])
                self.assertIn(truth['id'],q['survivor_ids'])
                self.assertLessEqual(q['spent'],2)
                self.assertFalse(q['unique_supported_conditionally'])

    def test_zero_budget(self):
        q=invoke(fixture(0))
        self.assertEqual(q['status'],'budget_exhausted');self.assertIsNone(q['next_observation'])
        self.assertEqual(q['survivor_count'],q['candidate_count']);self.assertEqual(q['spent'],0)
        self.assertEqual(q['minimax_worst_terminal_survivors'],q['candidate_count'])

    def test_singleton_does_not_stop(self):
        o=fixture(2,terms=0);q=invoke(o)
        self.assertTrue(q['singleton_under_family']);self.assertFalse(q['unique_supported_conditionally'])
        self.assertEqual(q['status'],'request_observation');step(o,1)
        q=invoke(o);self.assertEqual(q['status'],'all_candidates_refuted');self.assertEqual(q['spent'],1)
        self.assertIsNone(q['next_observation'])
        self.assertTrue(all(v is None for v in q['reserved_consensus_predictions'].values()))

    def test_complete_with_singleton(self):
        o=fixture(40,terms=0)
        while invoke(o)['next_observation'] is not None:step(o,0)
        q=invoke(o);self.assertTrue(q['validation_complete']);self.assertTrue(q['unique_supported_conditionally'])
        self.assertEqual(q['status'],'validation_complete');self.assertEqual(q['spent'],7)

    def test_empty_family(self):
        o=fixture(2,terms=0)
        o['discovery']['observations'][0]['observed']=1
        c,d=o['contract'],o['discovery'];r=propose(c,_digest(c),d,_digest(d))
        o['proposal']=r['proposal'];o['design']['proposal_sha256']=r['proposal_sha256'];binding(o)
        q=invoke(o);self.assertEqual(q['status'],'no_candidate_after_discovery');self.assertEqual(q['survivor_count'],0)

    def test_unaffordable_points(self):
        o=fixture(1);o['design']['costs']=dict.fromkeys('bcdef',2);binding(o)
        self.assertEqual(invoke(o)['status'],'budget_exhausted')

    def test_preserve_reserved_predictions_without_observations(self):
        q=invoke(fixture())
        self.assertEqual(set(q['reserved_consensus_predictions']),{'g','h'})
        for k in ('reserved_outcomes_used','observations_acquired','validation_independence_verified',
                  'policy_chronology_verified','family_complete_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(q[k],False)

    def test_branch_counts(self):
        q=invoke(fixture());self.assertEqual(sum(q['next_observation']['branch_survivor_counts']),q['survivor_count'])

    def test_transcript_not_requested_rejected_even_repinned(self):
        o=fixture(strategy='fixed')
        for bad in ('a','c','g','unknown'):
            with self.subTest(point=bad):
                o['transcript']['observations']=[{'point':bad,'observed':0}]
                with self.assertRaises(ValueError):invoke(o)

    def test_repeat_rejected(self):
        o=fixture(strategy='fixed');step(o,0)
        o['transcript']['observations'].append(dict(o['transcript']['observations'][0]))
        with self.assertRaises(ValueError):invoke(o)

    def test_after_budget_rejected(self):
        o=fixture(1,strategy='fixed');step(o,0);o['transcript']['observations'].append({'point':'c','observed':0})
        with self.assertRaises(ValueError):invoke(o)

    def test_after_refutation_rejected(self):
        o=fixture(5,terms=0,strategy='fixed');step(o,1);o['transcript']['observations'].append({'point':'c','observed':0})
        with self.assertRaises(ValueError):invoke(o)

    def test_change_cost_or_strategy_after_history_rejected(self):
        for changes in ({'strategy':'greedy'},{'budget':3},{'costs':dict.fromkeys('bcdef',2)}):
            o=fixture(strategy='fixed');step(o,0);o['design'].update(changes)
            with self.assertRaises(ValueError):invoke(o)

    def test_proposal_subset_rejected_even_repinned(self):
        o=fixture();o['proposal']['candidates'].pop()
        o['design']['proposal_sha256']=_digest(o['proposal']);binding(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_altered_prediction_rejected_even_repinned(self):
        o=fixture();o['proposal']['candidates'][0]['predictions']['g']^=1
        o['design']['proposal_sha256']=_digest(o['proposal']);binding(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_nonstructured_rejected(self):
        o=fixture();c,d=o['contract'],o['discovery'];r=propose(c,_digest(c),d,_digest(d),'minimum')
        o['proposal']=r['proposal'];o['design']['proposal_sha256']=r['proposal_sha256'];binding(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_wrong_pins(self):
        for k in ('contract','discovery','proposal','design','transcript'):
            with self.subTest(k=k),self.assertRaises(ValueError):invoke(fixture(),{k:'0'*64})

    def test_bad_design(self):
        for key,bad in [('schema',True),('budget',True),('budget',-1),('budget',41),('costs',{'b':1}),
                        ('costs',dict.fromkeys('bcdef',0)),('costs',dict.fromkeys('bcdef',6)),
                        ('costs',dict.fromkeys('bcdef',True)),('costs',dict.fromkeys('bcdefg',1)),
                        ('strategy','random'),('contract_sha256','0'*64),('proposal_sha256','0'*64),
                        ('kind','other'),('extra',1)]:
            with self.subTest(key=key,bad=bad):
                o=fixture();o['design'][key]=bad;binding(o)
                with self.assertRaises(ValueError):invoke(o)

    def test_no_more_than_eight_validation_points(self):
        o=fixture();c=o['contract'];c['features'].append('w')
        c['points']=[{'id':f'p{i:02d}','values':dict(zip(c['features'],v)),
                      'role':'discovery' if i==0 else 'validation' if i<10 else 'reserved'}
                     for i,v in enumerate(product((0,1),repeat=4))]
        c['bases'][0]['predictions']=dict.fromkeys((p['id'] for p in c['points']),0)
        d=o['discovery'];d['contract_sha256']=_digest(c);d['observations']=[{'point':'p00','observed':0}]
        r=propose(c,_digest(c),d,_digest(d))
        o['proposal']=r['proposal'];o['design'].update(contract_sha256=_digest(c),proposal_sha256=r['proposal_sha256'],
                                                     costs=dict.fromkeys(r['proposal']['validation_point_ids'],1));binding(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_bad_observations(self):
        for obs in [{'point':'b','observed':True},{'point':'b','observed':2},{'point':'b','observed':None},
                    {'point':'b','observed':0,'extra':1},'invalid']:
            o=fixture(strategy='fixed');o['transcript']['observations']=[obs]
            with self.subTest(obs=obs),self.assertRaises(ValueError):invoke(o)

    def test_bad_transcript(self):
        for key,bad in [('schema',True),('design_sha256','0'*64),('observations',{}),('extra',1)]:
            o=fixture();o['transcript'][key]=bad
            with self.subTest(key=key),self.assertRaises(ValueError):invoke(o)


class ValidationDesignCliTests(unittest.TestCase):
    def call(self,o,bad_pin=None):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            args=[sys.executable,'-m','athenas_zero','plan-validation']
            for k,v in o.items():
                p=Path(folder)/(k+'.json');p.write_text(json.dumps(v))
                args.extend(('--'+k,str(p),'--'+k+'-sha256','0'*64 if k==bad_pin else _digest(v)))
            return subprocess.run(args,env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)

    def test_recommendation(self):
        r=self.call(fixture());self.assertEqual(r.returncode,0)
        q=json.loads(r.stdout);self.assertEqual(q['version'],'0.2.34');self.assertEqual(q['status'],'request_observation')

    def test_budget_terminal(self):
        r=self.call(fixture(0));self.assertEqual(r.returncode,4)
        self.assertEqual(json.loads(r.stdout)['status'],'budget_exhausted')

    def test_refuted(self):
        o=fixture(2,terms=0);step(o,1);r=self.call(o)
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'all_candidates_refuted')

    def test_completed_singleton(self):
        o=fixture(40,terms=0)
        while invoke(o)['next_observation'] is not None:step(o,0)
        self.assertEqual(self.call(o).returncode,0)

    def test_pin_rejected(self):
        r=self.call(fixture(),bad_pin='design');self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

    def test_replay_rejected(self):
        o=fixture(strategy='fixed');o['transcript']['observations']=[{'point':'c','observed':0}]
        r=self.call(o);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')


if __name__=='__main__':unittest.main()
