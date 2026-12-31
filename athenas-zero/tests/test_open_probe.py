"""E-039: open response envelopes, coverage contest, guarantees, pinned inputs."""
import unittest
import json
import os
import subprocess
import sys
import tempfile
from copy import deepcopy
from itertools import product
from pathlib import Path
from athenas_zero.open_probe import plan,read_contract
from athenas_zero.portuguese import _digest


def config(name='c0',y=0,e=0,a=0,t=0):
    return {'id':name,'content_max_errors':e,'audit_max_errors':a,'total_max_errors':t,
            'groups':[{'id':'g0','probes':['a','b'],'max_errors':e}],'audit_predictions':{'x':y}}


def pattern(name='u0',h=None,c='c0',responses=None):
    return {'id':name,'hypothesis':h,'configuration':c,
            'responses':{'a':None,'b':1,'x':0} if responses is None else responses}


def ct(patterns=((0,0),(1,0)),configs=None,outside=None,costs=(1,1,1),available=(True,)*3,budget=3):
    return {'schema':1,'kind':'finite_open_audit_probe','budget':budget,
        'probes':[{'id':p,'channel':'content' if p!='x' else 'audit','cost':c,'available':a} for p,c,a in zip('abx',costs,available)],
        'hypotheses':[{'id':f'h{i}','predictions':dict(zip('ab',row))} for i,row in enumerate(patterns)],
        'configurations':[config(),config('c1',1)] if configs is None else configs,
        'outside_patterns':[pattern()] if outside is None else outside}


def transcript(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}


def run(c,obs=(),mode='optimal'):
    t=transcript(c,obs);return plan(c,_digest(c),t,_digest(t),mode)


class OpenProbeTests(unittest.TestCase):
    def setUp(self):self.c=ct()
    def test_initial_guarantees(self):
        o=run(self.c)
        self.assertEqual(o['coverage'],'ambiguous')
        self.assertEqual(o['minimum_guaranteed_decision_costs'],{'coverage':1,'content_decision':2,'pair_decision':3})
        self.assertEqual(o['optimal_worst_residual'],{'coverage_ambiguity':0,'known_hypotheses':1,'known_pairs':1})
    def test_inside_sentinel(self):
        o=run(self.c,[('b',0)])
        self.assertEqual(o['coverage'],'inside_only')
        self.assertFalse(o['outside_only_conditionally'])
    def test_outside_sentinel(self):
        o=run(self.c,[('b',1)])
        self.assertEqual(o['status'],'outside_only_under_declared_envelope')
        self.assertTrue(o['outside_only_conditionally'])
        self.assertFalse(o['unknown_identity_verified'])
        self.assertEqual(o['surviving_known_pairs'],[])
    def test_single_known_pair_blocked_by_outside(self):
        o=run(self.c,[('a',0),('x',0)])
        self.assertEqual(o['surviving_known_pairs'],[{'hypothesis':'h0','configuration':'c0'}])
        self.assertEqual(o['coverage'],'ambiguous')
        self.assertFalse(o['known_pair_identified_conditionally'])
        self.assertEqual(o['recommendation']['probe'],'b')
    def test_single_known_pair_safe(self):
        o=run(self.c,[('a',0),('x',0),('b',0)])
        self.assertEqual(o['status'],'identified_known_pair_under_envelope')
        self.assertTrue(o['known_hypothesis_identified_conditionally'])
        self.assertTrue(o['known_configuration_identified_conditionally'])
    def test_partial_content_inside_only(self):
        o=run(self.c,[('a',0),('b',0)])
        self.assertTrue(o['known_hypothesis_identified_conditionally'])
        self.assertFalse(o['known_pair_identified_conditionally'])
    def test_partial_content_ambiguous_not_identified(self):
        o=run(self.c,[('a',0),('x',0)])
        self.assertFalse(o['known_hypothesis_identified_conditionally'])
    def test_inconsistent_all(self):
        o=run(self.c,[('b',1),('x',1)])
        self.assertEqual(o['status'],'inconsistent_under_all_envelopes')
        self.assertTrue(all(v is None for v in o['minimum_guaranteed_decision_costs'].values()))
    def test_wildcard_precludes_coverage_guarantee(self):
        c=ct(outside=[pattern(c=None,responses=dict.fromkeys('abx'))])
        o=run(c)
        self.assertIsNone(o['minimum_guaranteed_decision_costs']['coverage'])
        self.assertEqual(len(o['coverage_overlapping_known_pairs']),4)
    def test_wildcard_never_accepts_even_full_history(self):
        c=ct(outside=[pattern(c=None,responses=dict.fromkeys('abx'))])
        o=run(c,[('a',0),('b',0),('x',0)])
        self.assertEqual(o['status'],'coverage_unresolved')
        self.assertFalse(o['known_pair_identified_conditionally'])
    def test_wildcard_can_exclude_known(self):
        c=ct(outside=[pattern(c=None,responses=dict.fromkeys('abx'))])
        self.assertTrue(run(c,[('b',1)])['outside_only_conditionally'])
    def test_overlap_non_wildcard(self):
        c=ct(outside=[pattern(responses={'a':0,'b':0,'x':0})])
        o=run(c)
        self.assertEqual(o['coverage_overlapping_known_pairs'],[{'known_pair':{'hypothesis':'h0','configuration':'c0'},'shared_response_count':1}])
        self.assertIsNone(o['minimum_guaranteed_decision_costs']['pair_decision'])
    def test_blocked_sentinel(self):
        o=run(ct(available=(True,False,True)))
        self.assertIsNone(o['minimum_guaranteed_decision_costs']['coverage'])
        self.assertTrue(o['coverage_overlapping_known_pairs'])
    def test_coverage_priority_one_budget(self):
        o=run(ct(budget=1))
        self.assertEqual(o['recommendation']['probe'],'b')
        self.assertEqual(o['optimal_worst_residual']['coverage_ambiguity'],0)
    def test_closed_identification_rejected_at_budget(self):
        o=run(ct(budget=2),[('a',0),('x',0)])
        self.assertEqual(o['status'],'coverage_unresolved')
    def test_unknown_patterns_no_switch(self):
        c=ct(outside=[pattern('u0',responses={'a':0,'b':1,'x':0}),pattern('u1',c='c1',responses={'a':1,'b':1,'x':1})])
        o=run(c,[('a',0),('x',1)])
        self.assertEqual(o['compatible_outside_pattern_ids'],[])
        self.assertEqual(o['coverage'],'inside_only')
    def test_annotation_not_automatic_prediction(self):
        c=ct(outside=[pattern(c='c0',responses={'a':0,'b':1,'x':1})])
        o=run(c,[('b',1),('x',1)])
        self.assertTrue(o['outside_only_conditionally'])
        self.assertEqual(o['compatible_outside_annotations'],[{'id':'u0','hypothesis':None,'configuration':'c0'}])
    def test_unknown_configuration_annotation(self):
        c=ct(outside=[pattern(h='h0',c=None,responses={'a':0,'b':1,'x':None})])
        self.assertEqual(run(c,[('b',1)])['compatible_outside_annotations'],[{'id':'u0','hypothesis':'h0','configuration':None}])
    def test_duplicate_signature_no_vote(self):
        o=run(self.c);self.c['outside_patterns'].append(pattern('u1'))
        q=run(self.c)
        for k in ('minimum_guaranteed_decision_costs','optimal_worst_residual','coverage_overlapping_known_pairs'):
            self.assertEqual(o[k],q[k])
        self.assertEqual(o['recommendation']['probe'],q['recommendation']['probe'])
    def test_pattern_order_invariance(self):
        self.c['outside_patterns'].append(pattern('u1',c='c1',responses={'a':1,'b':1,'x':1}))
        o=run(self.c);self.c['outside_patterns'].reverse();q=run(self.c)
        self.assertEqual(o['recommendation'],q['recommendation'])
    def test_branch_exact(self):
        r=run(self.c)['recommendation']
        for y in (0,1):
            q=run(self.c,[(r['probe'],y)])
            self.assertEqual(r['branches'][str(y)]['known_pairs'],q['surviving_known_pairs'])
            self.assertEqual(r['branches'][str(y)]['outside_pattern_ids'],q['compatible_outside_pattern_ids'])
    def test_inside_error_allowed(self):
        c=ct(configs=[config(e=1,t=1)])
        o=run(c,[('b',1),('x',0)])
        self.assertEqual(o['coverage'],'ambiguous')
        self.assertFalse(o['outside_only_conditionally'])
    def test_content_vs_pair_decision(self):
        c=ct(patterns=((0,0),))
        o=run(c)
        self.assertEqual(o['minimum_guaranteed_decision_costs'],{'coverage':1,'content_decision':1,'pair_decision':2})
    def test_outside_only_is_decision_not_acceptance(self):
        o=run(self.c,[('b',1)])
        self.assertEqual(o['minimum_guaranteed_decision_costs'],{'coverage':0,'content_decision':0,'pair_decision':0})
        self.assertFalse(o['known_pair_identified_conditionally'])
    def test_zero_budget(self):
        o=run(ct(budget=0));self.assertEqual(o['status'],'coverage_unresolved')
    def test_known_ambiguity_terminal(self):
        o=run(ct(budget=1),[('b',0)])
        self.assertEqual(o['status'],'known_pair_unresolved')
    def test_flags_false(self):
        o=run(self.c)
        for k in ('outside_family_complete_verified','inside_error_bounds_verified','observations_acquired','hypothesis_truth_verified','unknown_identity_verified'):
            self.assertIs(o[k],False)
    def test_exhaustive_direct_histories(self):
        c=ct(configs=[config(e=1,t=1),config('c1',1)],outside=[pattern(),pattern('u1',h='h0',c=None,responses={'a':0,'b':None,'x':1})])
        for s in product((None,0,1),repeat=3):
            hist=[(p,y) for p,y in zip('abx',s) if y is not None]
            known=[]
            for h in c['hypotheses']:
                for k in c['configurations']:
                    fc={p for p,y in hist if p in 'ab' and h['predictions'][p]!=y}
                    fa={p for p,y in hist if p=='x' and k['audit_predictions'][p]!=y}
                    if len(fc)<=k['content_max_errors'] and len(fa)<=k['audit_max_errors'] and len(fc)+len(fa)<=k['total_max_errors']:
                        known.append({'hypothesis':h['id'],'configuration':k['id']})
            ext=[p['id'] for p in c['outside_patterns'] if all(p['responses'][j] is None or p['responses'][j]==y for j,y in hist)]
            o=run(c,hist)
            self.assertEqual(o['surviving_known_pairs'],known)
            self.assertEqual(o['compatible_outside_pattern_ids'],ext)
    def bad(self,mutate):
        c=deepcopy(self.c);mutate(c)
        with self.assertRaises(ValueError):run(c)
    def test_bad_kind(self):self.bad(lambda c:c.update(kind='finite_audit_binary_probe'))
    def test_no_outside(self):self.bad(lambda c:c.update(outside_patterns=[]))
    def test_too_many_patterns(self):self.bad(lambda c:c.update(outside_patterns=[pattern('u'+str(i)) for i in range(9)]))
    def test_duplicate_pattern_id(self):self.bad(lambda c:c['outside_patterns'].append(pattern()))
    def test_both_coordinates_known(self):self.bad(lambda c:c['outside_patterns'][0].update(hypothesis='h0'))
    def test_invalid_annotation_h(self):self.bad(lambda c:c['outside_patterns'][0].update(hypothesis='absent'))
    def test_invalid_annotation_c(self):self.bad(lambda c:c['outside_patterns'][0].update(configuration='absent'))
    def test_bool_response(self):self.bad(lambda c:c['outside_patterns'][0]['responses'].update(a=False))
    def test_out_of_range_response(self):self.bad(lambda c:c['outside_patterns'][0]['responses'].update(a=2))
    def test_missing_response(self):self.bad(lambda c:c['outside_patterns'][0]['responses'].pop('a'))
    def test_extra_response(self):self.bad(lambda c:c['outside_patterns'][0]['responses'].update(z=0))
    def test_extra_pattern_field(self):self.bad(lambda c:c['outside_patterns'][0].update(probability=0.5))
    def test_wrong_contract_pin(self):
        with self.assertRaises(ValueError):read_contract(self.c,'0'*64)
    def test_wrong_history_pin(self):
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),transcript(self.c),'0'*64)
    def test_repeat_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('a',0),('a',1)])
    def test_blocked_observation(self):
        with self.assertRaises(ValueError):run(ct(available=(True,False,True)),[('b',1)])
    def test_budget_exceeded(self):
        with self.assertRaises(ValueError):run(ct(budget=0),[('a',0)])
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):run(self.c,mode='closed')


class OpenProbeCLI(unittest.TestCase):
    def invoke(self,c,obs=(),contract_pin=None,transcript_pin=None):
        t=transcript(c,obs)
        with tempfile.TemporaryDirectory() as d:
            cp=Path(d)/'contract.json';tp=Path(d)/'transcript.json'
            cp.write_text(json.dumps(c));tp.write_text(json.dumps(t))
            root=Path(__file__).resolve().parents[1]
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-open-probe',
                '--probe-contract',str(cp),'--probe-contract-sha256',contract_pin or _digest(c),
                '--transcript',str(tp),'--transcript-sha256',transcript_pin or _digest(t)],
                env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)
    def test_cli_request(self):
        c=ct();r=self.invoke(c)
        self.assertEqual(r.returncode,0);o=json.loads(r.stdout)
        self.assertEqual(o['version'],'0.2.26')
        self.assertEqual({k:o[k] for k in run(c)},run(c))
    def test_cli_inside(self):
        r=self.invoke(ct(),[('a',0),('b',0),('x',0)])
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['status'],'identified_known_pair_under_envelope')
    def test_cli_outside(self):
        r=self.invoke(ct(),[('b',1)])
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'outside_only_under_declared_envelope')
    def test_cli_inconsistent(self):
        r=self.invoke(ct(),[('b',1),('x',1)])
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'inconsistent_under_all_envelopes')
    def test_cli_unresolved(self):
        r=self.invoke(ct(budget=0))
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'coverage_unresolved')
    def test_cli_bad_contract_pin(self):
        r=self.invoke(ct(),contract_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_bad_history_pin(self):
        r=self.invoke(ct(),transcript_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_invalid_pattern(self):
        c=ct();c['outside_patterns'][0]['responses']['a']=True
        r=self.invoke(c)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

if __name__=='__main__':
    unittest.main()
