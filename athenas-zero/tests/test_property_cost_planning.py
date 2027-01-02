"""E-053 frontier correctness, conservative early stop, strict binding and CLI."""
from copy import deepcopy
from itertools import product
import json,subprocess,sys,tempfile,unittest
from pathlib import Path

from athenas_zero.property_cost_planning import prepare,plan,_frontier,INF
from athenas_zero.property_validation_planning import plan as prior_plan
from athenas_zero.portuguese import _digest
from test_countermodel_planning import fixture,setup,run
from test_property_validation_planning import planner_policy
from test_partial_property_certification import policy,point,count,implies


def example(props=None,mode='preserve_maximum_floor',target=None,costs=None,answer=0,**kwargs):
    c,d,dt=fixture(**kwargs)
    if costs is not None:
        d['validation']['costs']=costs;dt['design_sha256']=_digest(d)
    p,vp,_,_=setup(c,d,dt,answer=answer)
    pp=policy(d,vp,props or [point('c','c')]);ap=planner_policy(d,vp,pp)
    cp={'schema':1,'kind':'property_cost_policy','joint_design_sha256':_digest(d),
        'planner_policy_sha256':_digest(ap),'mode':mode,'target_count':target}
    return (c,d,dt,p,vp,pp,ap,cp)


def bound(args):
    r=run(prepare,*args)
    return (*args,{'schema':1,'design_sha256':r['binding_sha256'],'observations':[]}),r


def finish(args,answers=None):
    answers=answers or dict.fromkeys('bc',0)
    while True:
        output=run(plan,*args);r=output['planning'];nxt=r['next_observation']
        if nxt is None:return output
        p=nxt['point'];args[-1]['observations'].append({'point':p,'observed':answers[p]})


class CostPlanningTests(unittest.TestCase):
    def test_frontier_eliminates_dominated_equal_cost_points(self):
        self.assertEqual(_frontier((0,0,1,1,3,INF)),[
            {'worst_additional_cost':0,'guaranteed_certified_count':1},
            {'worst_additional_cost':1,'guaranteed_certified_count':3},
            {'worst_additional_cost':3,'guaranteed_certified_count':4}])

    def test_simple_frontier_exact_and_maximum_floor(self):
        args,r=bound(example([point('a','a'),point('b','b'),point('c','c')],terms=2))
        self.assertEqual(r['root_frontier'],[{'worst_additional_cost':i,'guaranteed_certified_count':i+1} for i in (0,1,2)])
        self.assertEqual(r['target_count'],3);self.assertEqual(r['minimum_worst_case_cost'],2)

    def test_unequal_cost_and_explicit_floor(self):
        args,r=bound(example([point('b','b'),point('c','c')],mode='explicit_floor',target=1,
                             vb=6,costs={'b':1,'c':5},terms=2))
        self.assertEqual(r['root_frontier'],[{'worst_additional_cost':0,'guaranteed_certified_count':0},
                         {'worst_additional_cost':1,'guaranteed_certified_count':1},
                         {'worst_additional_cost':6,'guaranteed_certified_count':2}])
        self.assertEqual(r['target_count'],1);self.assertEqual(r['maximum_guaranteed_certified_count'],2)
        self.assertEqual(run(plan,*args)['planning']['next_observation']['point'],'b')
        self.assertEqual(finish(args)['planning']['spent'],1)

    def test_infeasible_explicit_floor_rejected(self):
        with self.assertRaises(ValueError):bound(example([point('reserved','d')],mode='explicit_floor',target=1))
        with self.assertRaises(ValueError):bound(example([point('b','b'),point('c','c')],mode='explicit_floor',target=2,vb=1))

    def test_voluntary_stop_forces_abstention_even_if_all_survivors_internal(self):
        args,r=bound(example(terms=2))
        self.assertEqual(r['target_count'],1);self.assertEqual(r['minimum_worst_case_cost'],1)
        z=finish(args);p=z['planning']
        self.assertEqual(p['spent'],1);self.assertTrue(p['voluntary_stop']);self.assertEqual(p['status'],'property_target_reached')
        self.assertEqual(p['coverage'],'known_only');self.assertEqual(p['outside_family_compatible_count'],0)
        self.assertEqual(p['decision'],'abstain');self.assertFalse(p['conditional_membership_accepted_by_rule'])
        self.assertEqual(z['property_assessment']['terminal_certified_property_count'],1)

    def test_natural_stop_can_keep_guarded_membership(self):
        args,r=bound(example([point('b','b'),point('c','c')],terms=2))
        z=finish(args);self.assertFalse(z['planning']['voluntary_stop'])
        self.assertEqual(z['planning']['decision'],'conditional_membership_supported')
        self.assertFalse(z['scientific_acceptance'])

    def test_zero_target_stops_without_acquisition(self):
        args,r=bound(example(mode='explicit_floor',target=0,terms=2))
        z=run(plan,*args);p=z['planning']
        self.assertEqual(p['spent'],0);self.assertTrue(p['voluntary_stop']);self.assertIsNone(p['next_observation'])
        self.assertEqual(p['decision'],'abstain')
        self.assertTrue(p['candidate_observations_are_hypothetical_after_target'])

    def test_zero_maximum_floor_does_not_claim_reserved(self):
        args,r=bound(example([point('r','d')]))
        self.assertEqual(r['target_count'],0);self.assertEqual(r['minimum_worst_case_cost'],0)
        z=run(plan,*args);self.assertEqual(z['property_assessment']['terminal_certified_property_count'],0)
        self.assertTrue(z['planning']['voluntary_stop']);self.assertFalse(z['reserved_outcomes_used'])

    def test_already_identified_property_cost_zero(self):
        args,r=bound(example([point('a','a')]))
        self.assertEqual(r['target_count'],1);self.assertEqual(r['minimum_worst_case_cost'],0)
        z=run(plan,*args);self.assertEqual(z['property_assessment']['properties'][0]['invariant_value'],0)
        self.assertEqual(z['property_assessment']['terminal_certified_property_count'],1)

    def test_adaptive_cost_bound_all_responses(self):
        costs=[]
        for b,c in product((0,1),repeat=2):
            args,r=bound(example([implies('i','b','c')],terms=2))
            self.assertEqual(r['minimum_worst_case_cost'],2)
            assert r['target_count']==1
            z=finish(args,{'b':b,'c':c});p=z['planning'];costs.append(p['spent'])
            self.assertLessEqual(p['spent'],r['minimum_worst_case_cost'])
            self.assertEqual(z['property_assessment']['properties'][0]['invariant_value'],int(not b or c))
        self.assertEqual(set(costs),{1,2})

    def test_full_prior_floor_preserved_all_small_branches(self):
        for cap in (0,1):
            for a,b,c in product((0,1),repeat=3):
                args,r=bound(example([point('b','b'),point('c','c'),count('n','bc',0,1)],terms=2,vcap=cap,answer=a))
                z=finish(args,{'b':b,'c':c})
                self.assertGreaterEqual(z['property_assessment']['terminal_certified_property_count'],r['target_count'])
                self.assertLessEqual(z['planning']['spent'],r['minimum_worst_case_cost'])
                c0,d,dt,p,vp,pp,ap,cp,vt=args
                from athenas_zero.property_validation_planning import prepare as prior_prepare
                pb=run(prior_prepare,*args[:-2])
                pt={'schema':1,'design_sha256':pb['binding_sha256'],'observations':[]}
                old=run(prior_plan,*args[:-2],pt)
                self.assertEqual(old['planning']['minimax_guaranteed_certified_count_under_model'],r['target_count'])

    def test_wrong_policy_fields_rejected(self):
        for key,val in [('schema',True),('mode','wrong'),('target_count',0),('planner_policy_sha256','0'*64),('future',{'b':1})]:
            args=example();args[-1][key]=val
            with self.subTest(key=key),self.assertRaises(ValueError):run(prepare,*args)

    def test_explicit_bad_counts_rejected(self):
        for target in (None,True,-1,2,0.5):
            with self.subTest(target=target),self.assertRaises(ValueError):run(prepare,*example(mode='explicit_floor',target=target))

    def test_repin_policy_invalidates_existing_binding(self):
        args,r=bound(example())
        args[-2]['mode']='explicit_floor';args[-2]['target_count']=0
        with self.assertRaises(ValueError):run(plan,*args)

    def test_wrong_binding_and_digest_rejected(self):
        args,r=bound(example())
        args[-1]['design_sha256']=r['property_validation_binding_sha256']
        with self.assertRaises(ValueError):run(plan,*args)
        args,r=bound(example());pairs=[x for obj in args for x in (obj,_digest(obj))]
        pairs[-3]='0'*64
        with self.assertRaises(ValueError):plan(*pairs)

    def test_post_stop_observation_rejected(self):
        args,r=bound(example(terms=2));finish(args)
        p=next(x for x in 'bc' if x!=args[-1]['observations'][0]['point'])
        args[-1]['observations'].append({'point':p,'observed':0})
        with self.assertRaises(ValueError):run(plan,*args)

    def test_wrong_or_reserved_point_rejected(self):
        for p in ('b','d'):
            args,r=bound(example())
            self.assertEqual(run(plan,*args)['planning']['next_observation']['point'],'c')
            args[-1]['observations'].append({'point':p,'observed':0})
            with self.assertRaises(ValueError):run(plan,*args)

    def test_future_data_rejected(self):
        args,r=bound(example());args[-1]['reserved_outcomes']={'d':0}
        with self.assertRaises(ValueError):run(plan,*args)

    def test_prefix_certificate_absent_even_for_invariant(self):
        args,r=bound(example([point('a','a'),point('c','c')]))
        z=run(plan,*args)
        self.assertEqual(z['property_assessment']['properties'][0]['invariant_value'],0)
        self.assertIsNone(z['property_assessment']['properties'][0]['certificate_sha256'])

    def test_terminal_certificate_bound_to_cost_and_prior_planner(self):
        args,r=bound(example());z=finish(args)['property_assessment'];q=z['properties'][0]
        keys=('contract_sha256','joint_design_sha256','discovery_transcript_sha256','proposal_sha256','validation_policy_sha256',
             'validation_binding_sha256','validation_transcript_sha256','property_policy_sha256','planner_policy_sha256','cost_policy_sha256')
        self.assertEqual(z['cost_policy_sha256'],_digest(args[-2]))
        data={k:q[k] for k in ('property','invariant_value','true_table_count','false_table_count','class_counts','true_witness','false_witness')}
        self.assertEqual(q['certificate_sha256'],_digest({'schema':1,'kind':'conditional_partial_property_certificate',
                                                           **{k:z[k] for k in keys},**data}))

    def test_no_budget_transfer_and_no_envelope_stop(self):
        args,r=bound(example([point('a','a')],vb=0,db=8))
        z=run(plan,*args);self.assertEqual(z['planning']['spent'],0)
        self.assertEqual(z['planning']['status'],'budget_exhausted');self.assertFalse(z['planning']['voluntary_stop'])
        args,r=bound(example([point('a','a')],answer=1,pattern=dict.fromkeys('abc',0)))
        z=run(plan,*args);self.assertEqual(z['planning']['status'],'no_compatible_alternative')
        self.assertFalse(z['planning']['voluntary_stop']);self.assertGreater(z['planning']['residual_compatible_count'],0)

    def test_no_promotion_and_deterministic_nonmutation(self):
        args,r=bound(example());before=deepcopy(args);a=run(plan,*args)
        self.assertEqual(a,run(plan,*args));self.assertEqual(before,args)
        for k in ('membership_guard_relaxed','operational_policy_changed','scientific_acceptance','observations_acquired',
                  'reserved_outcomes_used','new_hypothesis_promoted','property_promoted_to_fact','cost_policy_chronology_verified'):
            self.assertIs(a[k],False)

    def test_cli_prepare_plan_and_bad_pin(self):
        args,r=bound(example())
        with tempfile.TemporaryDirectory() as directory:
            names=('contract','design','discovery-transcript','proposal','policy','property-policy','planner-policy','cost-policy','transcript')
            flags=[]
            for name,obj in zip(names,args):
                p=Path(directory)/(name+'.json');p.write_text(json.dumps(obj));flags.extend(['--'+name,str(p),'--'+name+'-sha256',_digest(obj)])
            base=[sys.executable,'-m','athenas_zero']
            a=subprocess.run(base+['prepare-property-cost']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(a.returncode,0,a.stderr);self.assertEqual(json.loads(a.stdout)['binding_sha256'],r['binding_sha256'])
            cmd=base+['plan-property-cost']+flags
            b=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(b.returncode,0,b.stderr)
            self.assertEqual(json.loads(b.stdout)['version'],'0.2.40')
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
