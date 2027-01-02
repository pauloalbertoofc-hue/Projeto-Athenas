"""E-051 partial logical certificates, adversarial alternatives and replay integrity."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest

from athenas_zero.partial_property_certification import assess,_Masks,_unanimity
from athenas_zero.countermodel_planning import plan_validation
from athenas_zero.portuguese import _digest
from test_countermodel_planning import fixture,setup,finish,run


def policy(d,vp,props):
    return {'schema':1,'kind':'partial_property_policy','joint_design_sha256':_digest(d),
            'validation_policy_sha256':_digest(vp),'properties':props}

def point(pid,p,value=1):return {'id':pid,'kind':'point_is','point':p,'value':value}
def count(pid,pts,lo,hi):return {'id':pid,'kind':'count_in_range','points':list(pts),'lower':lo,'upper':hi}
def parity(pid,pts,val):return {'id':pid,'kind':'parity_is','points':list(pts),'value':val}
def implies(pid,a,b):return {'id':pid,'kind':'implies','antecedent':a,'consequent':b}

def example(props=None,**kwargs):
    c,d,dt=fixture(**kwargs);p,vp,vt,_=setup(c,d,dt)
    pp=policy(d,vp,props or [point('a1','a'),point('d1','d')])
    return c,d,dt,p,vp,vt,pp

def terminal(args,answers=None):
    c,d,dt,p,vp,vt,pp=args;finish(c,d,dt,p,vp,vt,answers);return run(assess,*args)


class PartialPropertyTests(unittest.TestCase):
    def test_clean_partial_conclusion_without_membership(self):
        args=example();r=terminal(args)
        self.assertEqual(r['membership_decision_unchanged'],'abstain')
        self.assertFalse(r['conditional_membership_accepted_by_rule'])
        a,b=r['properties']
        self.assertEqual(a['decision'],'conditional_property_refuted')
        self.assertEqual(a['invariant_value'],0);self.assertIsNotNone(a['certificate_sha256'])
        self.assertEqual(b['decision'],'abstain');self.assertIsNone(b['certificate_sha256'])
        self.assertEqual(r['terminal_certified_property_count'],1)

    def test_reserved_value_not_inferred_from_internal_unanimity(self):
        r=terminal(example());q=r['properties'][1]
        self.assertEqual(q['internal_only_invariant_value'],0)
        self.assertTrue(q['internal_only_unanimity_not_certified'])
        self.assertEqual(q['false_witness']['classification'],'internal')
        self.assertEqual(q['true_witness']['classification'],'residual')
        self.assertEqual(q['true_witness']['table']['d'],1)

    def test_threshold_robust_with_one_error_and_no_unary(self):
        args=example([point('b','b'),point('c','c'),count('within','bc',0,1),parity('par','bc',0)],vcap=1)
        result=terminal(args);qs=result['properties']
        self.assertEqual([x['invariant_value'] for x in qs],[None,None,1,None])
        self.assertEqual(qs[2]['false_table_count'],0)
        self.assertEqual(qs[2]['decision'],'conditional_property_supported')

    def test_threshold_involving_reserved_unknown(self):
        r=terminal(example([count('atmost','abcd',0,1),point('r','d')]))
        self.assertEqual([x['invariant_value'] for x in r['properties']],[1,None])
        self.assertFalse(r['reserved_outcomes_used'])

    def test_implication_invariant_without_claiming_consequent(self):
        r=terminal(example([implies('if','a','d'),point('reserved','d')]))
        self.assertEqual(r['properties'][0]['invariant_value'],1)
        self.assertIsNone(r['properties'][1]['invariant_value'])

    def test_negative_property_certified_from_full_universe(self):
        r=terminal(example([count('some','bc',1,2),parity('odd','bc',1)]))
        self.assertEqual([q['decision'] for q in r['properties']],['conditional_property_refuted']*2)

    def test_declared_external_class_not_excluded(self):
        args=example([point('q','d')],pattern={'a':0,'b':None,'c':None})
        r=terminal(args);q=r['properties'][0]
        self.assertGreater(q['class_counts']['declared_external']['true'],0)
        self.assertIsNone(q['invariant_value'])

    def test_external_pattern_shadow_does_not_change_membership(self):
        args=example([point('q','a',0)],terms=2,pattern={'a':0,'b':None,'c':None})
        r=terminal(args);self.assertEqual(r['membership_decision_unchanged'],'abstain')
        self.assertEqual(r['properties'][0]['invariant_value'],1)
        self.assertFalse(r['membership_guard_changed'])

    def test_empty_internal_envelope_not_vacuous(self):
        c,d,dt=fixture(pattern=dict.fromkeys('abc',0));p,vp,vt,_=setup(c,d,dt,answer=1)
        pp=policy(d,vp,[point('d','d'),point('a','a')])
        result=run(assess,c,d,dt,p,vp,vt,pp)
        self.assertEqual(result['compatible_class_counts']['internal'],0)
        self.assertIsNone(result['properties'][0]['internal_only_invariant_value'])
        self.assertEqual(result['properties'][1]['invariant_value'],1)
        self.assertEqual(result['membership_decision_unchanged'],'abstain')

    def test_no_vacuous_unanimity(self):
        self.assertIsNone(_unanimity(0,0));self.assertIsNone(_unanimity(1,1))
        self.assertEqual(_unanimity(3,0),1);self.assertEqual(_unanimity(0,2),0)

    def test_prefix_invariant_not_terminal_certificate(self):
        args=example([point('q','a',0)]);r=run(assess,*args)
        self.assertEqual(r['status'],'await_validation')
        self.assertEqual(r['properties'][0]['invariant_value'],1)
        self.assertEqual(r['properties'][0]['decision'],'await_validation')
        self.assertIsNone(r['properties'][0]['certificate_sha256'])

    def test_budget_exhaustion_allowed_terminal_but_no_future_leak(self):
        args=example([point('a','a'),point('b','b')],vb=0)
        r=run(assess,*args)
        self.assertEqual(r['validation_status'],'budget_exhausted')
        self.assertEqual(r['properties'][0]['invariant_value'],0)
        self.assertIsNone(r['properties'][1]['invariant_value'])

    def test_mask_truth_exhaustive_all_kinds(self):
        masks=_Masks(tuple('abcd'))
        props=[point('a','a',0),point('d','d',1),count('x','abc',1,2),count('y','abcd',0,2),
               parity('p','acd',0),implies('i','b','d')]
        for word in range(16):
            t={p:(word>>i)&1 for i,p in enumerate('abcd')}
            expected=[not t['a'],t['d'],1<=sum(t[x] for x in 'abc')<=2,sum(t.values())<=2,
                      sum(t[x] for x in 'acd')%2==0,not t['b'] or t['d']]
            for q,y in zip(props,expected):self.assertEqual(bool(masks.truth(q)&(1<<word)),bool(y))
        self.assertEqual(sum(x.bit_count() for x in masks.count_layers('abcd')),16)

    def test_mask_large_domain_exact_cardinality(self):
        from math import comb
        ids=tuple(f'p{i:02}' for i in range(16));masks=_Masks(ids)
        self.assertEqual([x.bit_count() for x in masks.count_layers(ids)],[comb(16,i) for i in range(17)])
        self.assertEqual(masks.truth(parity('p',ids,1)).bit_count(),32768)

    def test_property_policy_binding_and_certificate_changes(self):
        args=example([point('a','a',0)]);r=terminal(args);a=r['properties'][0]['certificate_sha256']
        args[-1]['properties'].append(point('d','d'));q=run(assess,*args)
        self.assertNotEqual(a,q['properties'][0]['certificate_sha256'])
        self.assertEqual(r['membership_decision_unchanged'],q['membership_decision_unchanged'])
        args[-1]['validation_policy_sha256']='0'*64
        with self.assertRaises(ValueError):run(assess,*args)

    def test_wrong_pins_rejected(self):
        args=example()
        pairs=[x for obj in args for x in (obj,_digest(obj))]
        pairs[-1]='0'*64
        with self.assertRaises(ValueError):assess(*pairs)

    def test_duplicate_identity_and_definition_rejected(self):
        for props in ([point('a','a'),point('a','b')],[point('a','a'),point('b','a')]):
            with self.assertRaises(ValueError):run(assess,*example(props))

    def test_invalid_properties_rejected(self):
        for prop in (point('a','unknown'),point('a','a',True),count('a','bc',0,2),
                     count('a','cb',0,1),count('a','bb',0,1),count('a','bc',2,1),count('a','bc',True,1),
                     parity('a','b',0),parity('a','bc',2),implies('a','a','a'),{'id':'a','kind':'unknown'}):
            with self.subTest(prop=prop),self.assertRaises(ValueError):run(assess,*example([prop]))

    def test_reject_future_evidence_in_policy(self):
        args=example();args[-1]['reserved_outcomes']={'d':0}
        with self.assertRaises(ValueError):run(assess,*args)

    def test_reject_uncommitted_validation_observation(self):
        args=example()
        args[-2]['observations']=[{'point':'d','observed':1}]
        with self.assertRaises(ValueError):run(assess,*args)

    def test_replay_guard_identical_and_no_data_mutation(self):
        args=example(terms=2);r=terminal(args);prior=deepcopy(args)
        direct=run(plan_validation,*args[:-1])
        self.assertEqual(r['conditional_membership_accepted_by_rule'],direct['conditional_membership_accepted_by_rule'])
        self.assertEqual(r['next_observation'],direct['next_observation'])
        self.assertEqual(r,run(assess,*args));self.assertEqual(prior,args)
        for field in ('membership_guard_changed','operational_policy_changed','scientific_acceptance','observations_acquired',
                      'reserved_outcomes_used','new_hypothesis_promoted','property_promoted_to_fact','property_policy_chronology_verified'):
            self.assertIs(r[field],False)

    def test_error_bound_violation_can_invalidate_conditional_certificate(self):
        r=terminal(example([point('p','a',0)]))
        self.assertEqual(r['properties'][0]['invariant_value'],1)
        hypothetical_actual={'a':1,'b':0,'c':0,'d':0}
        self.assertNotEqual(int(hypothetical_actual['a']==0),r['properties'][0]['invariant_value'])
        self.assertFalse(r['discovery_error_bound_verified'])

    def test_cli_success_and_invalid_policy(self):
        args=example();terminal(args)
        with tempfile.TemporaryDirectory() as directory:
            command=[sys.executable,'-m','athenas_zero','assess-partial-properties']
            for name,obj in zip(('contract','design','discovery-transcript','proposal','policy','transcript','property-policy'),args):
                path=Path(directory)/(name+'.json');path.write_text(json.dumps(obj));command+=['--'+name,str(path),'--'+name+'-sha256',_digest(obj)]
            q=subprocess.run(command,capture_output=True,text=True);self.assertEqual(q.returncode,0,q.stderr)
            result=json.loads(q.stdout);self.assertEqual(result['version'],'0.2.42')
            self.assertEqual(result['membership_decision_unchanged'],'abstain')
            self.assertEqual(subprocess.run(command[:-1]+['0'*64],capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
