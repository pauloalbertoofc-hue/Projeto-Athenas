"""E-047 validation protocol, exact worlds, unchanged absten­tion and CLI."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess,sys,tempfile,unittest
from athenas_zero.guarded_discovery import plan as discovery,plan_validation as old_plan
from athenas_zero.countermodel_planning import prepare,plan_validation,_word_matches
from athenas_zero.portuguese import _digest
from athenas_zero.residual_abstention import assess


def fixture(terms=0,dcap=0,vcap=0,db=1,vb=2,pattern=None):
    c={'schema':1,'kind':'finite_sparse_correction','features':['x','y'],'max_degree':2,'max_terms':terms,
       'points':[{'id':p,'values':dict(zip(('x','y'),v)),
                  'role':'discovery' if p=='a' else 'validation' if p in 'bc' else 'reserved'}
                 for p,v in zip('abcd',product((0,1),repeat=2))],
       'bases':[{'id':'base','predictions':dict.fromkeys('abcd',0)}]}
    d={'schema':1,'kind':'guarded_discovery_design','contract_sha256':_digest(c),
       'discovery':{'strategy':'fixed','budget':db,'costs':{'a':1},'max_errors':dcap},
       'validation':{'strategy':'minimax','budget':vb,'costs':{'b':1,'c':1},'max_errors':vcap},
       'outside_patterns':[{'id':'ext_a','predictions':dict.fromkeys('abc',1) if pattern is None else pattern}]}
    dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
    return c,d,dt


def run(fn,*objects):
    args=[]
    for x in objects:args.extend((x,_digest(x)))
    return fn(*args)


def setup(c,d,dt,mode='countermodel_minimax',answer=0):
    while True:
        r=run(discovery,c,d,dt)
        if not r['next_observation']:break
        dt['observations'].append({'point':r['next_observation']['point'],'observed':answer})
    prop=r['proposal']
    policy={'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':_digest(d),'mode':mode}
    p=run(prepare,c,d,dt,prop,policy)
    vt={'schema':1,'design_sha256':p['binding_sha256'],'observations':[]}
    return prop,policy,vt,r


def finish(c,d,dt,p,pol,v,answers=None):
    answers=answers or {'b':0,'c':0}
    while True:
        r=run(plan_validation,c,d,dt,p,pol,v)
        if r['next_observation'] is None:return r
        point=r['next_observation']['point'];v['observations'].append({'point':point,'observed':answers[point]})


class CountermodelPlanningTests(unittest.TestCase):
    def test_world_bit_encoding_all_dimensions(self):
        for n in (4,8,16):
            for i in range(n):
                mask=_word_matches(n,i)
                self.assertEqual(mask.bit_count(),(1<<n)//2)
                for w in (0,1,2,(1<<i)-1,1<<i,(1<<n)-1):
                    self.assertEqual((mask>>w)&1,(w>>i)&1)

    def test_prepare_bound_to_policy_and_proposal(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt)
        r=run(prepare,c,d,dt,p,pol)
        self.assertEqual(r['binding_sha256'],v['design_sha256'])
        self.assertEqual(r['binding']['policy_sha256'],_digest(pol))
        self.assertEqual(r['binding']['proposal_sha256'],_digest(p))

    def test_initial_state_counts_and_rec(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);r=run(plan_validation,c,d,dt,p,pol,v)
        self.assertEqual(r['compatible_table_count'],8);self.assertEqual(r['known_survivor_count'],1)
        self.assertEqual(r['outside_family_compatible_count'],7)
        self.assertEqual(r['decision'],'await_observation')
        self.assertTrue(r['next_observation']['point'] in ('b','c'))

    def test_counterexample_prevents_acceptance(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);r=finish(c,d,dt,p,pol,v)
        self.assertEqual(r['residual_compatible_count'],1);self.assertEqual(r['coverage'],'known_only')
        self.assertEqual(r['residual_witness'],{'a':0,'b':0,'c':0,'d':1});self.assertEqual(r['decision'],'abstain')

    def test_positive_without_identity(self):
        c,d,dt=fixture(terms=2);p,pol,v,_=setup(c,d,dt);r=finish(c,d,dt,p,pol,v)
        self.assertEqual(r['known_survivor_count'],2);self.assertEqual(r['outside_family_compatible_count'],0)
        self.assertEqual(r['decision'],'conditional_membership_supported');self.assertFalse(r['scientific_acceptance'])

    def test_no_pooled_cota(self):
        c,d,dt=fixture(dcap=1,vcap=0);p,pol,v,_=setup(c,d,dt);r=finish(c,d,dt,p,pol,v)
        self.assertEqual(r['compatible_table_count'],4)
        self.assertEqual(r['outside_family_compatible_count'],3)

    def test_no_budget_transfer(self):
        c,d,dt=fixture(db=8,vb=0);p,pol,v,_=setup(c,d,dt);r=run(plan_validation,c,d,dt,p,pol,v)
        self.assertEqual(r['discovery_spent'],1);self.assertEqual(r['spent'],0)
        self.assertEqual(r['status'],'budget_exhausted')

    def test_empty_envelope_stops_with_residuals(self):
        c,d,dt=fixture(pattern=dict.fromkeys('abc',0));p,pol,v,_=setup(c,d,dt,answer=1)
        r=run(plan_validation,c,d,dt,p,pol,v);self.assertEqual(r['status'],'no_compatible_alternative')
        self.assertGreater(r['residual_compatible_count'],0);self.assertEqual(r['decision'],'abstain')

    def test_outside_only_continues(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt,answer=1);r=run(plan_validation,c,d,dt,p,pol,v)
        self.assertEqual(r['coverage'],'outside_only');self.assertIsNotNone(r['next_observation'])
        r=finish(c,d,dt,p,pol,v,{'b':1,'c':1});self.assertEqual(r['decision'],'abstain')

    def test_baseline_matches_e045_and_e046_all_histories(self):
        for cap in (0,1):
            for bits in product((0,1),repeat=3):
                c,d,dt=fixture(terms=2,dcap=cap,vcap=cap)
                p,pol,v,old=setup(c,d,dt,'envelope_minimax',bits[0])
                obs=dict(zip('bc',bits[1:]))
                while True:
                    r=run(plan_validation,c,d,dt,p,pol,v)
                    ev={'schema':1,'design_sha256':old['validation_binding_sha256'],'observations':v['observations']}
                    q=run(old_plan,c,d,dt,p,ev)
                    for field in ('minimax_worst_terminal_score','coverage','known_survivor_ids','outside_survivor_ids','spent'):
                        self.assertEqual(r[field],q[field])
                    point=r['next_observation']['point'] if r['next_observation'] else None
                    self.assertEqual(point,q['next_observation']['point'] if q['next_observation'] else None)
                    if point is None:
                        policy={'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':_digest(d),'mode':'residual_guarded'}
                        z=run(assess,c,d,dt,p,ev,policy)
                        self.assertEqual(z['decision'],r['decision'])
                        self.assertEqual(z['residual_compatible_count'],r['residual_compatible_count'])
                        break
                    v['observations'].append({'point':point,'observed':obs[point]})

    def test_observation_transcript_cannot_use_reserved(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt)
        v['observations'].append({'point':'d','observed':0})
        with self.assertRaises(ValueError):run(plan_validation,c,d,dt,p,pol,v)

    def test_wrong_recommendation_rejected_even_repinned(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);q=run(plan_validation,c,d,dt,p,pol,v)
        wrong=next(x for x in 'bc' if x!=q['next_observation']['point'])
        v['observations'].append({'point':wrong,'observed':0})
        with self.assertRaises(ValueError):run(plan_validation,c,d,dt,p,pol,v)

    def test_repeated_point_rejected(self):
        c,d,dt=fixture(terms=2);p,pol,v,_=setup(c,d,dt);q=run(plan_validation,c,d,dt,p,pol,v)
        point=q['next_observation']['point'];v['observations']=[{'point':point,'observed':0}]*2
        with self.assertRaises(ValueError):run(plan_validation,c,d,dt,p,pol,v)

    def test_policy_change_rejected_by_binding(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);pol['mode']='envelope_minimax'
        with self.assertRaises(ValueError):run(plan_validation,c,d,dt,p,pol,v)

    def test_proposal_modified_rejected(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);p['candidates']=[]
        with self.assertRaises(ValueError):run(prepare,c,d,dt,p,pol)

    def test_discovery_must_be_terminal(self):
        c,d,dt=fixture()
        policy={'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':_digest(d),'mode':'countermodel_minimax'}
        with self.assertRaises(ValueError):run(prepare,c,d,dt,{},policy)

    def test_validation_mode_must_be_minimax(self):
        c,d,dt=fixture();d['validation']['strategy']='fixed';dt['design_sha256']=_digest(d)
        with self.assertRaises(ValueError):setup(c,d,dt)

    def test_pin_and_mode_schema_rejections(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt)
        for field,value in [('schema',True),('mode','tuned'),('joint_design_sha256','0'*64)]:
            bad=deepcopy(pol);bad[field]=value
            with self.assertRaises(ValueError):run(prepare,c,d,dt,p,bad)
        args=[]
        for x in (c,d,dt,p,pol,v):args.extend((x,_digest(x)))
        args[-1]='0'*64
        with self.assertRaises(ValueError):plan_validation(*args)

    def test_no_mutation_deterministic_no_promotion(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt);before=deepcopy((c,d,dt,p,pol,v))
        q=run(plan_validation,c,d,dt,p,pol,v);self.assertEqual(q,run(plan_validation,c,d,dt,p,pol,v))
        self.assertEqual(before,(c,d,dt,p,pol,v))
        for f in ('scientific_acceptance','outside_coverage_verified','unknown_probability_estimated',
                  'reserved_outcomes_used','observations_acquired','policy_chronology_verified',
                  'validation_independence_verified','discovery_error_bound_verified','validation_error_bound_verified',
                  'hypothesis_truth_verified','new_hypothesis_promoted'):self.assertIs(q[f],False)

    def test_cli_prepare_plan(self):
        c,d,dt=fixture();p,pol,v,_=setup(c,d,dt)
        with tempfile.TemporaryDirectory() as tmp:
            def invoke(cmd,objs):
                args=[sys.executable,'-m','athenas_zero',cmd]
                for name,obj in objs.items():
                    f=Path(tmp)/(name+'.json');f.write_text(json.dumps(obj),encoding='utf-8')
                    args+=['--'+name,str(f),'--'+name+'-sha256',_digest(obj)]
                return subprocess.run(args,capture_output=True,text=True,check=False)
            objs={'contract':c,'design':d,'discovery-transcript':dt,'proposal':p,'policy':pol}
            z=invoke('prepare-countermodel-validation',objs);self.assertEqual(z.returncode,0,z.stderr)
            self.assertEqual(json.loads(z.stdout)['binding_sha256'],v['design_sha256'])
            objs['transcript']=v;z=invoke('plan-countermodel-validation',objs)
            self.assertEqual(z.returncode,0,z.stderr)
            finish(c,d,dt,p,pol,v);z=invoke('plan-countermodel-validation',objs)
            self.assertEqual(z.returncode,4,z.stderr)
