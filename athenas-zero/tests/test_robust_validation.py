"""E-042 bounded-error, explicit outside envelope, replay and CLI."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from athenas_zero.induction import propose
from athenas_zero.portuguese import _digest
from athenas_zero.robust_validation import plan, _RobustPlanner
from athenas_zero.validation_design import plan as exact_plan
from test_validation_design import fixture as exact_fixture


def fixture(budget=5,strategy='fixed',terms=0,errors=1,patterns='opposite'):
    o=exact_fixture(budget,strategy,terms)
    d=o['design']
    ext=[] if patterns=='none' else [{'id':'outside','predictions':dict.fromkeys(d['costs'],None if patterns=='wildcard' else 1)}]
    d.update(kind='robust_validation_design',max_errors=errors,outside_patterns=ext)
    bind(o)
    return o


def bind(o):
    o['transcript']['design_sha256']=_digest(o['design'])


def invoke(o,fn=plan,pins=None):
    args=[];pins=pins or {}
    for k in ('contract','discovery','proposal','design','transcript'):
        args.extend((o[k],pins.get(k,_digest(o[k]))))
    return fn(*args)


def add(o,y,fn=plan):
    q=invoke(o,fn);p=q['next_observation']['point']
    o['transcript']['observations'].append({'point':p,'observed':y})
    return q


class RobustValidationTests(unittest.TestCase):
    def test_one_discrepancy_preserves_truth(self):
        o=fixture();add(o,1);q=invoke(o)
        self.assertEqual(q['known_survivor_count'],1)
        self.assertEqual(list(q['known_discrepancies'].values()),[1])
        self.assertEqual(q['coverage'],'ambiguous')

    def test_two_discrepancies_remove_truth(self):
        o=fixture();add(o,1);add(o,1);q=invoke(o)
        self.assertEqual(q['known_survivor_count'],0);self.assertEqual(q['coverage'],'outside_only')
        self.assertEqual(list(q['known_discrepancies'].values()),[2])

    def test_two_error_bound(self):
        o=fixture(errors=2);add(o,1);add(o,1)
        self.assertEqual(invoke(o)['known_survivor_count'],1)
        add(o,1);self.assertEqual(invoke(o)['known_survivor_count'],0)

    def test_guard_excludes_external_only_after_bound(self):
        o=fixture();add(o,0)
        self.assertEqual(invoke(o)['coverage'],'ambiguous')
        add(o,0);q=invoke(o);self.assertEqual(q['coverage'],'known_only')
        self.assertTrue(q['guarded_singleton_under_envelope'])
        self.assertFalse(q['unique_supported_conditionally'])

    def test_wildcard_matches_both_and_suppresses_consensus(self):
        o=fixture(40,patterns='wildcard');add(o,1)
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertEqual(q['outside_discrepancies'],{'outside':0})
        self.assertEqual(q['coverage'],'ambiguous');self.assertFalse(q['guarded_singleton_under_envelope'])
        self.assertTrue(all(v is None for v in q['reserved_consensus_predictions'].values()))
        self.assertTrue(q['validation_complete'])

    def test_complete_guarded_singleton_and_coherent_unmodeled_counterexample(self):
        o=fixture(40)
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertTrue(q['unique_supported_conditionally'])
        self.assertFalse(q['hypothesis_truth_verified'])
        # Same transcript from a full truth table differing only on reserved g.
        # The unseen alternative is not represented by the singleton or declared pattern.
        truth=dict(o['proposal']['candidates'][0]['predictions']);truth['g']^=1
        self.assertTrue(all(truth[x['point']]==x['observed'] for x in o['transcript']['observations']))
        self.assertNotIn('h_'+_digest(truth),q['known_survivor_ids'])
        self.assertNotEqual(truth['g'],q['reserved_consensus_predictions']['g'])

    def test_closed_is_not_guard(self):
        o=fixture(40,patterns='none')
        while invoke(o)['next_observation'] is not None:add(o,0)
        q=invoke(o);self.assertTrue(q['singleton_under_envelope'])
        self.assertFalse(q['external_guard_declared']);self.assertFalse(q['guarded_singleton_under_envelope'])
        self.assertFalse(q['unique_supported_conditionally'])

    def test_no_compatible_alternative_and_no_more_requests(self):
        o=fixture(40,errors=0);add(o,0);add(o,1);q=invoke(o)
        self.assertEqual(q['status'],'no_compatible_alternative');self.assertEqual(q['coverage'],'inconsistent')
        self.assertIsNone(q['next_observation'])
        o['transcript']['observations'].append({'point':'e','observed':0})
        with self.assertRaises(ValueError):invoke(o)

    def test_external_still_tested_after_internal_refutation(self):
        o=fixture(40,errors=0);add(o,1);q=invoke(o)
        self.assertEqual(q['coverage'],'outside_only');self.assertEqual(q['status'],'request_observation')

    def test_empty_internal_proposal_with_outside(self):
        o=fixture();c,d=o['contract'],o['discovery'];d['observations'][0]['observed']=1
        r=propose(c,_digest(c),d,_digest(d));o['proposal']=r['proposal'];o['design']['proposal_sha256']=r['proposal_sha256'];bind(o)
        q=invoke(o);self.assertEqual(q['known_candidate_count'],0)
        self.assertEqual(q['coverage'],'outside_only');self.assertEqual(q['status'],'request_observation')

    def test_empty_internal_and_no_outside(self):
        o=fixture(patterns='none');c,d=o['contract'],o['discovery'];d['observations'][0]['observed']=1
        r=propose(c,_digest(c),d,_digest(d));o['proposal']=r['proposal'];o['design']['proposal_sha256']=r['proposal_sha256'];bind(o)
        self.assertEqual(invoke(o)['status'],'no_compatible_alternative')

    def test_zero_budget_and_flags(self):
        q=invoke(fixture(0,strategy='minimax'));self.assertEqual(q['status'],'budget_exhausted')
        self.assertEqual(q['minimax_worst_terminal_score'],[1,1]);self.assertEqual(q['spent'],0)
        for k in ('reserved_outcomes_used','observations_acquired','policy_chronology_verified','validation_independence_verified',
                  'error_bound_verified','outside_coverage_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(q[k],False)

    def test_robust_zero_error_closed_matches_e041(self):
        x=exact_fixture(4,'minimax',1);o=deepcopy(x)
        o['design'].update(kind='robust_validation_design',max_errors=0,outside_patterns=[]);bind(o)
        while True:
            eq=invoke(x,exact_plan);rq=invoke(o)
            self.assertEqual(eq['survivor_ids'],rq['known_survivor_ids'])
            self.assertEqual(eq['minimax_worst_terminal_survivors'],rq['minimax_worst_terminal_score'][1])
            self.assertEqual(eq['spent'],rq['spent'])
            if eq['next_observation'] is None:
                self.assertIsNone(rq['next_observation']);break
            self.assertEqual(eq['next_observation']['point'],rq['next_observation']['point'])
            add(x,0,exact_plan);add(o,0)

    def test_guard_objective_changes_optimal_choice(self):
        costs=dict(zip('abcd',(1,1,2,2)))
        rows=((0,0,0,0),(0,0,0,1),(0,0,1,0))
        candidates=[{'predictions':dict(zip(costs,t))} for t in rows]
        guard=_RobustPlanner(candidates,{'e':dict(zip(costs,(0,0,1,1)))},costs,1)
        closed=_RobustPlanner(candidates,{},costs,1)
        a=closed.choose(closed.full,closed.remaining,4,'minimax')
        b=guard.choose(guard.full,guard.remaining,4,'minimax')
        self.assertEqual((closed.ids[a],guard.ids[b]),('a','c'))
        self.assertEqual(guard.future(guard.full,guard.remaining,4,a),(1,3))
        self.assertEqual(guard.optimum(guard.full,guard.remaining,4),(1,2))

    def test_deterministic_no_mutation(self):
        o=fixture(strategy='minimax',terms=1);before=deepcopy(o)
        self.assertEqual(invoke(o),invoke(o));self.assertEqual(o,before)

    def test_discrepancy_layers_disjoint_and_wildcard_no_consumption(self):
        costs={'a':1,'b':1};ext={'w':dict.fromkeys(costs)}
        engine=_RobustPlanner([{'predictions':dict.fromkeys(costs,0)}],ext,costs,1)
        s=engine.transition(engine.full,0,1)
        self.assertEqual(s,(2,1));self.assertEqual(engine.counts(s),(1,1))
        s=engine.transition(s,1,1);self.assertEqual(s,(2,0))

    def test_ambiguous_with_external_consensus_suppressed(self):
        q=invoke(fixture())
        self.assertTrue(all(v is None for v in q['reserved_consensus_predictions'].values()))
        self.assertEqual(q['next_observation']['branches'][0]['known_remaining'],1)
        self.assertEqual(q['next_observation']['branches'][1]['known_remaining'],1)

    def test_replay_not_requested_even_repinned(self):
        for point in ('a','c','g','unknown'):
            o=fixture();o['transcript']['observations']=[{'point':point,'observed':0}]
            with self.subTest(point=point),self.assertRaises(ValueError):invoke(o)

    def test_repeat_and_over_budget(self):
        o=fixture(1);add(o,0)
        for p in ('b','c'):
            o['transcript']['observations'][1:]=[{'point':p,'observed':0}]
            with self.subTest(p=p),self.assertRaises(ValueError):invoke(o)

    def test_design_changed_after_history(self):
        for changed in ({'max_errors':2},{'outside_patterns':[]},{'budget':6},{'strategy':'minimax'}):
            o=fixture();add(o,0);o['design'].update(changed)
            with self.subTest(changed=changed),self.assertRaises(ValueError):invoke(o)

    def test_cherry_pick_proposal_even_repinned(self):
        o=fixture(terms=1);o['proposal']['candidates'].pop()
        o['design']['proposal_sha256']=_digest(o['proposal']);bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_nonstructured_proposal_rejected(self):
        o=fixture(terms=1);c,d=o['contract'],o['discovery'];r=propose(c,_digest(c),d,_digest(d),'minimum')
        o['proposal']=r['proposal'];o['design']['proposal_sha256']=r['proposal_sha256'];bind(o)
        with self.assertRaises(ValueError):invoke(o)

    def test_changed_pins(self):
        for k in ('contract','discovery','proposal','design','transcript'):
            with self.subTest(k=k),self.assertRaises(ValueError):invoke(fixture(),pins={k:'0'*64})

    def test_invalid_design_fields(self):
        for key,bad in [('max_errors',True),('max_errors',-1),('max_errors',3),('budget',True),('budget',41),
                        ('strategy','greedy'),('schema',True),('kind','x'),('costs',dict.fromkeys('bcdefg',1)),
                        ('costs',dict.fromkeys('bcdef',0)),('costs',dict.fromkeys('bcdef',True)),
                        ('contract_sha256','0'*64),('proposal_sha256','0'*64),('outside_patterns',{}),('extra',1)]:
            o=fixture();o['design'][key]=bad;bind(o)
            with self.subTest(key=key,bad=bad),self.assertRaises(ValueError):invoke(o)

    def test_invalid_external_tables(self):
        pattern={'id':'outside','predictions':dict.fromkeys('bcdef',1)}
        for patterns in ([pattern,pattern],[{'id':'wrong id','predictions':pattern['predictions']}],
                         [{'id':'ext','predictions':dict.fromkeys('bcdefg',1)}],
                         [{'id':'ext','predictions':dict.fromkeys('bcde',1)}],
                         [{'id':'ext','predictions':dict.fromkeys('bcdef',True)}],
                         [{'id':'ext','predictions':dict.fromkeys('bcdef',2)}],
                         [{'id':f'e{i}','predictions':dict.fromkeys('bcdef',None)} for i in range(9)]):
            o=fixture();o['design']['outside_patterns']=patterns;bind(o)
            with self.subTest(patterns=patterns),self.assertRaises(ValueError):invoke(o)

    def test_invalid_observation_and_transcript(self):
        for obs in ({'point':'b','observed':True},{'point':'b','observed':2},{'point':'b','observed':None},
                    {'point':'b','observed':0,'extra':1},'invalid'):
            o=fixture();o['transcript']['observations']=[obs]
            with self.subTest(obs=obs),self.assertRaises(ValueError):invoke(o)
        for key,bad in [('schema',True),('design_sha256','0'*64),('observations',{}),('extra',1)]:
            o=fixture();o['transcript'][key]=bad
            with self.subTest(key=key),self.assertRaises(ValueError):invoke(o)


class RobustValidationCliTests(unittest.TestCase):
    def call(self,o,bad_pin=None):
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            args=[sys.executable,'-m','athenas_zero','plan-robust-validation']
            for k,v in o.items():
                p=Path(folder)/(k+'.json');p.write_text(json.dumps(v))
                args.extend(('--'+k,str(p),'--'+k+'-sha256','0'*64 if k==bad_pin else _digest(v)))
            return subprocess.run(args,env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)

    def test_request(self):
        r=self.call(fixture());self.assertEqual(r.returncode,0)
        q=json.loads(r.stdout);self.assertEqual(q['version'],'0.2.37');self.assertEqual(q['status'],'request_observation')

    def test_budget_terminal(self):
        r=self.call(fixture(0));self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'budget_exhausted')

    def test_complete_guarded(self):
        o=fixture(40)
        while invoke(o)['next_observation'] is not None:add(o,0)
        self.assertEqual(self.call(o).returncode,0)

    def test_closed_partial_not_accepted(self):
        o=fixture(0,patterns='none');r=self.call(o);self.assertEqual(r.returncode,4)

    def test_invalid_pin(self):
        r=self.call(fixture(),bad_pin='design');self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

    def test_invalid_order(self):
        o=fixture();o['transcript']['observations']=[{'point':'c','observed':0}]
        r=self.call(o);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')


if __name__=='__main__':unittest.main()
