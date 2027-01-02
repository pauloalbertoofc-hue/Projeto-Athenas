"""E-052 exact planning, pinned replay, reserved isolation, and E-051 regressions."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest

from athenas_zero.property_validation_planning import prepare,plan,_PropertyPlanner,SCORE_ORDER
from athenas_zero.countermodel_planning import plan_validation
from athenas_zero.partial_property_certification import assess
from athenas_zero.portuguese import _digest
from test_countermodel_planning import fixture,setup,run
from test_partial_property_certification import policy,point,count,parity,implies


def planner_policy(d,vp,pp):
    return {'schema':1,'kind':'property_validation_planner_policy','joint_design_sha256':_digest(d),
            'validation_policy_sha256':_digest(vp),'property_policy_sha256':_digest(pp),'mode':'property_minimax'}


def example(props=None,answer=0,**kwargs):
    c,d,dt=fixture(**kwargs);p,vp,vt,_=setup(c,d,dt,answer=answer)
    pp=policy(d,vp,props or [point('goal','c')]);ap=planner_policy(d,vp,pp)
    args=(c,d,dt,p,vp,pp,ap)
    prepared=run(prepare,*args)
    tr={'schema':1,'design_sha256':prepared['binding_sha256'],'observations':[]}
    return (*args,tr),vt


def finish(args,answers=None):
    answers=answers or dict.fromkeys('bc',0)
    while True:
        r=run(plan,*args);nxt=r['planning']['next_observation']
        if nxt is None:return r
        p=nxt['point'];args[-1]['observations'].append({'point':p,'observed':answers[p]})


class PropertyPlannerTests(unittest.TestCase):
    def test_focus_chooses_different_point_at_equal_cost(self):
        args,base=example(vb=1)
        c,d,dt,p,vp,*_=args
        self.assertEqual(run(plan_validation,c,d,dt,p,vp,base)['next_observation']['point'],'b')
        r=run(plan,*args)['planning']
        self.assertEqual(r['next_observation']['point'],'c')
        self.assertEqual(r['minimax_guaranteed_certified_count_under_model'],1)
        self.assertEqual(r['score_order'],list(SCORE_ORDER))
        self.assertEqual([x['worst_terminal_score'][0] for x in r['candidate_observations']],[1,0])

    def test_both_focus_outcomes_certified_only_terminal(self):
        for answer in (0,1):
            args,_=example(vb=1)
            self.assertEqual(run(plan,*args)['property_assessment']['terminal_certified_property_count'],0)
            r=finish(args,{'c':answer});q=r['property_assessment']['properties'][0]
            self.assertEqual(q['invariant_value'],answer)
            self.assertIsNotNone(q['certificate_sha256'])
            self.assertEqual(r['planning']['decision'],'abstain')

    def test_certificate_binds_new_planner_and_transcript(self):
        args,_=example(vb=1)
        a=finish(args)['property_assessment'];q=a['properties'][0]
        self.assertEqual(a['planner_policy_sha256'],_digest(args[-2]))
        data={k:q[k] for k in ('property','invariant_value','true_table_count','false_table_count','class_counts','true_witness','false_witness')}
        pins={k:a[k] for k in ('contract_sha256','joint_design_sha256','discovery_transcript_sha256','proposal_sha256',
                               'validation_policy_sha256','validation_binding_sha256','validation_transcript_sha256','property_policy_sha256','planner_policy_sha256')}
        self.assertEqual(q['certificate_sha256'],_digest({'schema':1,'kind':'conditional_partial_property_certificate',**pins,**data}))

    def test_old_binding_cannot_be_replayed(self):
        args,base=example()
        with self.assertRaises(ValueError):run(plan,*args[:-1],base)
        c,d,dt,p,vp,pp,ap,vt=args
        with self.assertRaises(ValueError):run(assess,c,d,dt,p,vp,vt,pp)

    def test_catalog_change_requires_new_binding(self):
        args,_=example();c,d,dt,p,vp,pp,ap,vt=args
        pp['properties'].append(point('b','b'))
        with self.assertRaises(ValueError):run(prepare,*args[:-1])
        ap.update(planner_policy(d,vp,pp))
        self.assertNotEqual(run(prepare,*args[:-1])['binding_sha256'],vt['design_sha256'])
        with self.assertRaises(ValueError):run(plan,*args)

    def test_repin_does_not_allow_wrong_order(self):
        args,_=example(vb=1)
        args[-1]['observations'].append({'point':'b','observed':0})
        with self.assertRaises(ValueError):run(plan,*args)

    def test_reserve_never_recommended_or_replayed(self):
        args,_=example([point('reserved','d')]);r=run(plan,*args)
        self.assertNotIn('d',[x['point'] for x in r['planning']['candidate_observations']])
        self.assertEqual(r['planning']['minimax_guaranteed_certified_count_under_model'],0)
        args[-1]['observations'].append({'point':'d','observed':1})
        with self.assertRaises(ValueError):run(plan,*args)

    def test_reserved_property_remains_uncertain(self):
        args,_=example([point('r','d')],terms=2)
        r=finish(args)
        self.assertIsNone(r['property_assessment']['properties'][0]['invariant_value'])
        self.assertEqual(r['planning']['decision'],'conditional_membership_supported')
        self.assertFalse(r['scientific_acceptance'])

    def test_both_branch_scores_and_terminal_replay(self):
        args,_=example([point('x','c'),count('y','bc',0,1)],terms=2)
        initial=run(plan,*args)['planning']
        for row in initial['candidate_observations']:
            self.assertEqual(row['worst_terminal_score'],max(b['optimal_terminal_score'] for b in row['branches']))
        chosen=next(r for r in initial['candidate_observations'] if r['point']==initial['next_observation']['point'])
        self.assertEqual(chosen['worst_terminal_score'],initial['minimax_worst_terminal_score'])
        r=finish(args)['planning']
        self.assertEqual(r['candidate_observations'],[])
        self.assertIsNone(r['next_observation'])
        self.assertEqual(r['minimax_worst_terminal_score'][0],r['current_unresolved_properties'])

    def test_one_error_does_not_certify_point(self):
        args,_=example([point('p','c'),count('joint','bc',0,1)],terms=2,vcap=1)
        r=finish(args)
        self.assertEqual([q['invariant_value'] for q in r['property_assessment']['properties']],[None,1])

    def test_no_budget_transfer(self):
        args,_=example(db=8,vb=0)
        r=run(plan,*args)['planning']
        self.assertEqual(r['discovery_spent'],1)
        self.assertEqual(r['spent'],0);self.assertEqual(r['status'],'budget_exhausted')
        self.assertEqual(r['candidate_observations'],[])

    def test_no_observations_after_terminal(self):
        args,_=example(vb=1);finish(args)
        args[-1]['observations'].append({'point':'b','observed':0})
        with self.assertRaises(ValueError):run(plan,*args)

    def test_empty_envelope_guard_stops_even_with_residual_worlds(self):
        args,_=example([point('q','a')],pattern=dict.fromkeys('abc',0),answer=1)
        r=run(plan,*args)
        self.assertEqual(r['planning']['status'],'no_compatible_alternative')
        self.assertGreater(r['planning']['residual_compatible_count'],0)
        self.assertEqual(r['planning']['decision'],'abstain')
        self.assertEqual(r['property_assessment']['terminal_certified_property_count'],1)

    def test_all_observed_nonvacuous_guard_for_both_answers(self):
        for a,b,c in product((0,1),repeat=3):
            args,_=example([point('f','c'),parity('p','bc',0),implies('i','a','d')],terms=2,answer=a)
            res=finish(args,{'b':b,'c':c});r=res['planning']
            accept=bool(r['internal_compatible_count']) and not r['outside_family_compatible_count'] and not r['outside_survivor_count']
            self.assertEqual(r['conditional_membership_accepted_by_rule'],accept)
            self.assertEqual(res['property_assessment']['membership_decision_unchanged'],r['decision'])

    def test_empty_mask_not_vacuous(self):
        args,_=example();c,d,dt,p,vp,pp,ap,vt=args
        engine=_PropertyPlanner(c,_digest(c),d,_digest(d),dt,p,pp['properties'])
        try:self.assertEqual(engine.score(((0,),(0,)))[0],1)
        finally:engine.optimum.cache_clear();engine.unresolved.cache_clear()

    def test_invalid_policy_fields_and_pins(self):
        for key,value in [('schema',True),('mode','anything'),('property_policy_sha256','0'*64),('kind','unknown'),('answers',{'c':1})]:
            args,_=example();args[-2][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):run(prepare,*args[:-1])
        args,_=example();pairs=[x for o in args for x in (o,_digest(o))];pairs[-3]='0'*64
        with self.assertRaises(ValueError):plan(*pairs)

    def test_wrong_baseline_policy_rejected_even_if_repinned(self):
        args,_=example();c,d,dt,p,vp,pp,ap,vt=args
        vp['mode']='envelope_minimax';pp['validation_policy_sha256']=_digest(vp);ap.update(planner_policy(d,vp,pp))
        with self.assertRaises(ValueError):run(prepare,*args[:-1])

    def test_bad_proposal_rejected(self):
        args,_=example();args[3]['candidates']=[]
        with self.assertRaises(ValueError):run(prepare,*args[:-1])

    def test_invalid_value_reserved_and_future_data_rejected(self):
        for row in ({'point':'c','observed':True},{'point':'c','observed':0,'future':1}):
            args,_=example();args[-1]['observations'].append(row)
            with self.assertRaises(ValueError):run(plan,*args)

    def test_prefix_does_not_promote_or_mutate(self):
        args,_=example([point('d','a',0),point('v','c')]);before=deepcopy(args)
        r=run(plan,*args)
        self.assertEqual(r,run(plan,*args));self.assertEqual(args,before)
        for k in ('membership_guard_changed','operational_policy_changed','scientific_acceptance','reserved_outcomes_used',
                  'observations_acquired','new_hypothesis_promoted','property_promoted_to_fact','planner_policy_chronology_verified'):
            self.assertIs(r[k],False)
        self.assertEqual(r['property_assessment']['properties'][0]['invariant_value'],1)
        self.assertIsNone(r['property_assessment']['properties'][0]['certificate_sha256'])

    def test_cli_prepare_plan_and_bad_pin(self):
        args,_=example(vb=1)
        with tempfile.TemporaryDirectory() as directory:
            names=('contract','design','discovery-transcript','proposal','policy','property-policy','planner-policy','transcript')
            flags=[]
            for name,o in zip(names,args):
                p=Path(directory)/(name+'.json');p.write_text(json.dumps(o));flags.extend(['--'+name,str(p),'--'+name+'-sha256',_digest(o)])
            base=[sys.executable,'-m','athenas_zero']
            r=subprocess.run(base+['prepare-property-validation']+flags[:-4],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['binding_sha256'],args[-1]['design_sha256'])
            cmd=base+['plan-property-validation']+flags
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            parsed=json.loads(r.stdout);self.assertEqual(parsed['version'],'0.2.35')
            self.assertEqual(parsed['planning']['next_observation']['point'],'c')
            self.assertEqual(subprocess.run(cmd[:-1]+['0'*64],capture_output=True).returncode,2)

if __name__=='__main__':unittest.main()
