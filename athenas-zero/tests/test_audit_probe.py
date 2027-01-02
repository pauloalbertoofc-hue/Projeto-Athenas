"""E-038 joint pairs, cross-channel constraints, minimax and fail-closed CLI."""
import unittest
import json
import os
import subprocess
import sys
import tempfile
from copy import deepcopy
from itertools import product
from pathlib import Path
from athenas_zero.audit_probe import plan,read_contract
from athenas_zero.topology_probe import plan as topology_plan
from athenas_zero.portuguese import _digest


def config(name='c0',pred=(0,0,0),trusted='a',e=1,a=0,t=1):
    return {'id':name,'content_max_errors':e,'audit_max_errors':a,'total_max_errors':t,
        'groups':[{'id':'g0','probes':['a'],'max_errors':0 if trusted=='a' else e},
                  {'id':'g1','probes':['b'],'max_errors':0 if trusted=='b' else e}],
        'audit_predictions':dict(zip('xyz',pred))}


def defaults():
    return [config(),config('c1',(1,1,1),'b')]


def ct(patterns=((0,0),(1,1)),configs=None,costs=(1,1,1,1,1),available=(True,)*5,budget=5):
    probes=[{'id':p,'channel':'content' if p in 'ab' else 'audit','cost':c,'available':a}
            for p,c,a in zip('abxyz',costs,available)]
    return {'schema':1,'kind':'finite_audit_binary_probe','budget':budget,'probes':probes,
            'hypotheses':[{'id':f'h{i}','predictions':dict(zip('ab',pat))} for i,pat in enumerate(patterns)],
            'configurations':defaults() if configs is None else configs}


def transcript(c,obs=()):
    return {'schema':1,'contract_sha256':_digest(c),'observations':[{'probe':p,'observed':y} for p,y in obs]}


def run(c,obs=(),mode='optimal'):
    t=transcript(c,obs)
    return plan(c,_digest(c),t,_digest(t),mode)


class AuditTests(unittest.TestCase):
    def setUp(self):self.c=ct()
    def test_initial(self):
        o=run(self.c)
        self.assertEqual(o['minimum_guaranteed_identification_costs'],{'hypothesis':2,'configuration':1,'pair':2})
        self.assertEqual(o['optimal_lexicographic_residual'],{'hypotheses':1,'pairs':1})
        self.assertEqual(len(o['surviving_pairs']),4)
    def test_conflicting_content_pairs(self):
        o=run(self.c,[('a',0),('b',1)])
        self.assertEqual(o['surviving_pairs'],[{'hypothesis':'h0','configuration':'c0'},{'hypothesis':'h1','configuration':'c1'}])
        self.assertEqual(o['recommendation']['channel'],'audit')
        self.assertEqual(o['minimum_guaranteed_identification_costs'],{'hypothesis':1,'configuration':1,'pair':1})
    def test_audit_selects_content(self):
        o=run(self.c,[('a',0),('b',1),('x',0)])
        self.assertEqual(o['status'],'identified_pair_under_joint_contract')
        self.assertEqual(o['surviving_pairs'],[{'hypothesis':'h0','configuration':'c0'}])
    def test_audit_alone_identifies_config_not_hypothesis(self):
        o=run(self.c,[('x',0)])
        self.assertEqual(o['surviving_configurations'],['c0'])
        self.assertTrue(o['configuration_identified_conditionally'])
        self.assertFalse(o['hypothesis_identified_conditionally'])
    def test_single_hypothesis_continues_audit(self):
        o=run(ct(patterns=((0,0),)))
        self.assertTrue(o['hypothesis_identified_conditionally'])
        self.assertFalse(o['pair_identified_conditionally'])
        self.assertEqual(o['recommendation']['channel'],'audit')
    def test_single_hypothesis_no_audit_budget(self):
        o=run(ct(patterns=((0,0),),budget=0))
        self.assertEqual(o['status'],'identified_hypothesis_only_under_joint_contract')
        self.assertIsNone(o['recommendation'])
    def test_configuration_not_identifiable_but_hypothesis_is(self):
        c=ct(configs=[config(),config('c1',(0,0,0),'a')])
        o=run(c)
        self.assertEqual(o['minimum_guaranteed_identification_costs'],{'hypothesis':1,'configuration':None,'pair':None})
    def test_hypothesis_not_identifiable_but_configuration_is(self):
        o=run(ct(patterns=((0,0),(0,0))))
        self.assertEqual(o['minimum_guaranteed_identification_costs'],{'hypothesis':None,'configuration':1,'pair':None})
    def test_total_coupled_bound(self):
        c=ct(patterns=((0,0),),configs=[config('c0',trusted='a',a=1,t=1)])
        o=run(c,[('b',1),('x',1)])
        self.assertEqual(o['status'],'inconsistent_under_joint_contract')
        d=o['discrepancies_by_pair'][0]
        self.assertEqual((d['content'],d['audit'],d['total']),(1,1,2))
        self.assertTrue(d['total_exceeded'])
        self.assertFalse(d['content_exceeded'])
        self.assertFalse(d['audit_exceeded'])
    def test_separate_bounds_allow_both(self):
        c=ct(patterns=((0,0),),configs=[config('c0',a=1,t=2)])
        self.assertEqual(run(c,[('b',1),('x',1)])['surviving_hypotheses'],['h0'])
    def test_overlapping_groups_only_content(self):
        c=ct(patterns=((0,0),),configs=[config('c0',trusted='z',e=1,a=1,t=2)])
        c['configurations'][0]['groups'].append({'id':'g2','probes':['a','b'],'max_errors':1})
        d=run(c,[('a',1),('x',1)])['discrepancies_by_pair'][0]
        self.assertEqual(d['by_content_group'],{'g0':1,'g1':0,'g2':1})
        self.assertEqual(d['total'],2)
    def test_no_configuration_switch(self):
        c=ct(patterns=((0,0),))
        o=run(c,[('x',0),('b',1),('a',1)])
        self.assertEqual(o['surviving_pairs'],[])
    def test_no_hypothesis_switch(self):
        c=ct(configs=[config('c0',e=0,a=0,t=0)])
        self.assertEqual(run(c,[('a',0),('b',1)])['surviving_pairs'],[])
    def test_audit_error_tolerance(self):
        c=ct(configs=[config('c0',(0,0,0),'a',a=1,t=2),config('c1',(1,1,1),'b',a=1,t=2)])
        o=run(c,[('x',1)])
        self.assertEqual(o['surviving_configurations'],['c0','c1'])
        self.assertEqual(run(c,[('x',1),('y',0),('z',0)])['surviving_configurations'],['c0'])
    def test_audit_spoof_outside_bound(self):
        c=ct(patterns=((0,0),))
        o=run(c,[('x',1)])
        self.assertEqual(o['surviving_configurations'],['c1'])
        self.assertFalse(o['source_configuration_verified'])
    def test_pair_discrepancy_includes_eliminated(self):
        o=run(self.c,[('x',0)])
        self.assertEqual(len(o['discrepancies_by_pair']),4)
        c1=next(d for d in o['discrepancies_by_pair'] if d['configuration']=='c1')
        self.assertTrue(c1['audit_exceeded'])
    def test_lex_budget_one(self):
        o=run(ct(budget=1))
        self.assertEqual(o['optimal_lexicographic_residual'],{'hypotheses':2,'pairs':2})
        self.assertEqual(o['recommendation']['channel'],'audit')
    def test_branch_exact(self):
        r=run(self.c)['recommendation']
        for y in (0,1):
            q=run(self.c,[(r['probe'],y)])
            self.assertEqual(r['branches'][str(y)]['pairs'],q['surviving_pairs'])
    def test_audit_first(self):
        self.assertEqual(run(self.c,mode='audit_first')['recommendation']['channel'],'audit')
    def test_audit_blocked(self):
        o=run(ct(available=(True,True,False,False,False)))
        self.assertEqual(o['recommendation']['channel'],'content')
        self.assertIsNone(o['minimum_guaranteed_identification_costs']['configuration'])
    def test_content_blocked(self):
        o=run(ct(available=(False,False,True,True,True)))
        self.assertEqual(o['recommendation']['channel'],'audit')
        self.assertIsNone(o['minimum_guaranteed_identification_costs']['hypothesis'])
    def test_no_accessible(self):
        o=run(ct(available=(False,)*5))
        self.assertEqual(o['status'],'indistinguishable_under_joint_contract')
    def test_all_flags_false(self):
        o=run(self.c)
        for k in ('error_bounds_verified','source_configuration_verified','audit_predictions_verified','observations_acquired','hypothesis_truth_verified'):
            self.assertIs(o[k],False)
    def test_configuration_order_invariant(self):
        o=run(self.c);self.c['configurations'].reverse();q=run(self.c)
        for k in ('surviving_pairs','recommendation','optimal_lexicographic_residual','minimum_guaranteed_identification_costs'):
            self.assertEqual(o[k],q[k])
    def test_history_order_invariant(self):
        a=run(self.c,[('a',0),('x',0)]);b=run(self.c,[('x',0),('a',0)])
        self.assertEqual(a['surviving_pairs'],b['surviving_pairs'])
    def test_exhaustive_direct_counts(self):
        c=ct(configs=[config('c0',(0,0,0),'a',a=1,t=1),config('c1',(1,1,1),'b',a=1,t=2)])
        for s in product((None,0,1),repeat=5):
            hist=[(p,y) for p,y in zip('abxyz',s) if y is not None]
            expected=[]
            for h in c['hypotheses']:
                for k in c['configurations']:
                    fc={p for p,y in hist if p in 'ab' and h['predictions'][p]!=y}
                    fa={p for p,y in hist if p in 'xyz' and k['audit_predictions'][p]!=y}
                    if len(fc)<=k['content_max_errors'] and len(fa)<=k['audit_max_errors'] and len(fc)+len(fa)<=k['total_max_errors'] and all(len(fc.intersection(g['probes']))<=g['max_errors'] for g in k['groups']):
                        expected.append({'hypothesis':h['id'],'configuration':k['id']})
            self.assertEqual(run(c,hist)['surviving_pairs'],expected)
    def test_no_information_control(self):
        c=ct(configs=[config(),config('c1',(0,0,0),'b')])
        old={'schema':1,'kind':'finite_topology_binary_probe','budget':c['budget'],
             'probes':[{k:p[k] for k in ('id','cost','available')} for p in c['probes'] if p['channel']=='content'],
             'hypotheses':c['hypotheses'],'configurations':[{'id':k['id'],'global_max_errors':k['content_max_errors'],'groups':k['groups']} for k in c['configurations']]}
        for s in product((None,0,1),repeat=2):
            hist=[(p,y) for p,y in zip('ab',s) if y is not None]
            t=transcript(old,hist);o=topology_plan(old,_digest(old),t,_digest(t));q=run(c,hist)
            self.assertEqual(o['survivors'],q['surviving_hypotheses'])
            self.assertEqual(o['optimal_worst_residual'],q['optimal_lexicographic_residual']['hypotheses'])
            self.assertEqual(o['minimum_guaranteed_identification_cost'],q['minimum_guaranteed_identification_costs']['hypothesis'])
    def bad(self,mutate):
        c=deepcopy(self.c);mutate(c)
        with self.assertRaises(ValueError):run(c)
    def test_bad_kind(self):self.bad(lambda c:c.update(kind='finite_binary_probe'))
    def test_missing_channel(self):self.bad(lambda c:c['probes'][0].pop('channel'))
    def test_bad_channel(self):self.bad(lambda c:c['probes'][0].update(channel='other'))
    def test_duplicate_cross_channel_probe(self):self.bad(lambda c:c['probes'][2].update(id='a'))
    def test_no_audit(self):self.bad(lambda c:c.update(probes=c['probes'][:2]))
    def test_no_content(self):self.bad(lambda c:c.update(probes=c['probes'][2:]))
    def test_no_configs(self):self.bad(lambda c:c.update(configurations=[]))
    def test_duplicate_config(self):self.bad(lambda c:c['configurations'].append(config()))
    def test_extra_config_field(self):self.bad(lambda c:c['configurations'][0].update(probability=1))
    def test_bool_audit_limit(self):self.bad(lambda c:c['configurations'][0].update(audit_max_errors=True))
    def test_exceed_audit_limit(self):self.bad(lambda c:c['configurations'][0].update(audit_max_errors=3))
    def test_negative_total_limit(self):self.bad(lambda c:c['configurations'][0].update(total_max_errors=-1))
    def test_exceed_total_limit(self):self.bad(lambda c:c['configurations'][0].update(total_max_errors=5))
    def test_bool_total_limit(self):self.bad(lambda c:c['configurations'][0].update(total_max_errors=True))
    def test_missing_audit_prediction(self):self.bad(lambda c:c['configurations'][0]['audit_predictions'].pop('x'))
    def test_content_prediction_in_audit(self):self.bad(lambda c:c['configurations'][0]['audit_predictions'].update(a=0))
    def test_audit_prediction_in_hypothesis(self):self.bad(lambda c:c['hypotheses'][0]['predictions'].update(x=0))
    def test_audit_boolean_prediction(self):self.bad(lambda c:c['configurations'][0]['audit_predictions'].update(x=True))
    def test_group_contains_audit(self):self.bad(lambda c:c['configurations'][0]['groups'][0]['probes'].append('x'))
    def test_uncovered_content(self):self.bad(lambda c:c['configurations'][0]['groups'].pop())
    def test_invalid_contract_pin(self):
        with self.assertRaises(ValueError):read_contract(self.c,'0'*64)
    def test_invalid_transcript_pin(self):
        with self.assertRaises(ValueError):plan(self.c,_digest(self.c),transcript(self.c),'0'*64)
    def test_repeat_observation(self):
        with self.assertRaises(ValueError):run(self.c,[('x',0),('x',1)])
    def test_blocked_audit(self):
        with self.assertRaises(ValueError):run(ct(available=(True,True,False,True,True)),[('x',0)])
    def test_spend_exceeded(self):
        with self.assertRaises(ValueError):run(ct(budget=0),[('x',0)])
    def test_bad_mode(self):
        with self.assertRaises(ValueError):run(self.c,mode='random')


class AuditCLI(unittest.TestCase):
    def invoke(self,c,obs=(),contract_pin=None,transcript_pin=None):
        t=transcript(c,obs)
        with tempfile.TemporaryDirectory() as d:
            cp=Path(d)/'contract.json';tp=Path(d)/'transcript.json'
            cp.write_text(json.dumps(c));tp.write_text(json.dumps(t))
            root=Path(__file__).resolve().parents[1]
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-audit-probe',
                '--probe-contract',str(cp),'--probe-contract-sha256',contract_pin or _digest(c),
                '--transcript',str(tp),'--transcript-sha256',transcript_pin or _digest(t)],
                env={**os.environ,'PYTHONPATH':str(root/'src')},capture_output=True,text=True)
    def test_cli_request(self):
        c=ct();r=self.invoke(c)
        self.assertEqual(r.returncode,0);o=json.loads(r.stdout)
        self.assertEqual(o['version'],'0.2.35')
        self.assertEqual({k:o[k] for k in run(c)},run(c))
    def test_cli_pair(self):
        r=self.invoke(ct(),[('a',0),('x',0)])
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['status'],'identified_pair_under_joint_contract')
    def test_cli_hypothesis_only(self):
        r=self.invoke(ct(patterns=((0,0),),budget=0))
        self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)['status'],'identified_hypothesis_only_under_joint_contract')
    def test_cli_budget(self):
        r=self.invoke(ct(budget=0))
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'budget_limited')
    def test_cli_inconsistent(self):
        r=self.invoke(ct(),[('x',0),('y',1)])
        self.assertEqual(r.returncode,4);self.assertEqual(json.loads(r.stdout)['status'],'inconsistent_under_joint_contract')
    def test_cli_wrong_contract_pin(self):
        r=self.invoke(ct(),contract_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_wrong_history_pin(self):
        r=self.invoke(ct(),transcript_pin='0'*64)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
    def test_cli_invalid_audit_limit(self):
        c=ct();c['configurations'][0]['audit_max_errors']=3
        r=self.invoke(c)
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')

if __name__=='__main__':
    unittest.main()
