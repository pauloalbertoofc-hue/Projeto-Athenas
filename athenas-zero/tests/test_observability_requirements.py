"""E-050 exact structural certificates, fresh-design requirements and no data reuse."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json,subprocess,sys,tempfile,unittest

from athenas_zero.observability_requirements import assess,_minimum_schedules
from athenas_zero.portuguese import _digest
from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.residual_abstention import assess as residual_assess
from athenas_zero.induction import read_contract,compile_candidates
from test_countermodel_planning import fixture

ROOT=Path(__file__).resolve().parents[1]

def call(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
def pin(c,d,minimum=1,costs=None):
    d['contract_sha256']=_digest(c)
    return {'schema':1,'kind':'observability_requirements_policy','source_contract_sha256':_digest(c),
            'source_design_sha256':_digest(d),'minimum_reserved_points':minimum,
            'point_costs':costs or {**dict.fromkeys((x['id'] for x in c['points']),1),
                                   **d['discovery']['costs'],**d['validation']['costs']}}

def cylinder(db=2,vb=2,dc=0,vc=0,pattern=None):
    c,d,_=fixture(terms=0,db=db,vb=vb,dcap=dc,vcap=vc,
                  pattern={'a':None,'b':1,'c':None} if pattern is None else pattern)
    c['bases'].append({'id':'other','predictions':{'a':1,'b':0,'c':0,'d':0}})
    return c,d,pin(c,d)

def case(kind):
    data=json.loads((ROOT/'data/observability_requirements_v1/cases_calibration.json').read_text())
    x=next(x for x in data if x.get('probe_kind')==kind)
    return x['contract'],x['design'],x['policy']


class ObservabilityTests(unittest.TestCase):
    def test_all_coordinates_essential_singleton(self):
        c,d,_=fixture(terms=0);p=pin(c,d);r=call(assess,c,d,p)
        self.assertEqual(r['essential_point_ids'],list('abcd'))
        self.assertEqual(r['maximum_structural_reserve_points'],0)
        self.assertEqual(r['status'],'reserve_constraint_impossible')
        for point,w in r['essential_coordinate_witnesses'].items():
            self.assertEqual(w['internal_table'],dict.fromkeys('abcd',0))
            self.assertEqual(w['external_table'],{x:int(x==point) for x in 'abcd'})

    def test_cylindrical_family_admits_fresh_reserve(self):
        c,d,p=cylinder();r=call(assess,c,d,p)
        self.assertEqual(r['essential_point_ids'],list('bcd'))
        self.assertEqual(r['nonessential_point_ids'],['a'])
        self.assertEqual(r['essential_points_in_source_reserve'],['d'])
        self.assertEqual(r['status'],'guarded_universal_possible')
        self.assertEqual(r['minimum_guarded_schedule_within_budget']['reserved_point_ids'],['a'])
        self.assertEqual(r['minimum_guarded_schedule_within_budget']['total_cost'],3)

    def test_derived_pattern_no_invented_previously_reserved_prediction(self):
        c,d,p=cylinder();r=call(assess,c,d,p)
        new=r['affordable_class_template_for_fresh_experiment'];dd=new['design'];cc=new['contract']
        self.assertEqual(dd['outside_patterns'][0]['predictions'],{'b':1,'c':None,'d':None})
        self.assertEqual([x['id'] for x in cc['points'] if x['role']=='reserved'],['a'])
        self.assertEqual(_digest(cc),new['contract_sha256']);self.assertEqual(_digest(dd),new['design_sha256'])
        self.assertEqual(dd['contract_sha256'],new['contract_sha256'])
        self.assertTrue(r['template_guarded_recommendation'])

    def test_guard_shadow_blocks_universal_guard_not_class(self):
        c,d,p=cylinder(pattern=dict.fromkeys('abc'));r=call(assess,c,d,p)
        self.assertEqual(r['status'],'class_possible_guard_blocked')
        self.assertEqual(r['guard_shadow_pattern_ids'],['ext_a'])
        self.assertTrue(r['universal_class_discrimination_within_budget'])
        self.assertFalse(r['universal_guarded_discrimination_within_budget'])
        self.assertIsNone(r['minimum_guarded_schedule_without_budget'])
        self.assertFalse(r['template_guarded_recommendation'])

    def test_budget_failure_separate_from_structural_failure(self):
        c,d,p=cylinder(db=1,vb=1);r=call(assess,c,d,p)
        self.assertEqual(r['status'],'additional_budget_required')
        self.assertEqual(r['minimum_guarded_schedule_without_budget']['total_cost'],3)
        self.assertIsNone(r['minimum_class_schedule_within_budget'])
        self.assertIsNone(r['affordable_class_template_for_fresh_experiment'])

    def test_both_noisy_phases_cannot_discriminate_adjacent_tables(self):
        c,d,p=cylinder(dc=1,vc=1);r=call(assess,c,d,p)
        self.assertEqual(r['status'],'error_or_phase_capacity_impossible')
        self.assertTrue(r['reserve_constraint_possible'])
        self.assertEqual(r['clean_phase_capacity'],0)

    def test_one_noisy_phase_needs_free_filler_without_shrinking_reserve(self):
        c,d,p=cylinder(dc=0,vc=1);r=call(assess,c,d,p)
        self.assertEqual(r['status'],'error_or_phase_capacity_impossible')
        self.assertTrue(r['reserve_constraint_possible'])
        self.assertIsNone(r['minimum_class_schedule_without_budget'])

    def test_noisy_phase_only_nonessential_observed(self):
        c,d,p=case('one_noisy');r=call(assess,c,d,p);row=r['minimum_guarded_schedule_within_budget']
        self.assertEqual(len(r['essential_point_ids']),6)
        self.assertEqual(set(row['discovery_point_ids']),set(r['essential_point_ids']))
        self.assertTrue(set(row['validation_point_ids'])<=set(r['nonessential_point_ids']))
        self.assertEqual(row['total_cost'],7)
        self.assertEqual(len(row['reserved_point_ids']),1)

    def test_single_clean_phase_capacity_exceeded(self):
        c,d,p=case('phase_capacity');r=call(assess,c,d,p)
        self.assertEqual(len(r['essential_point_ids']),14);self.assertEqual(r['clean_phase_capacity'],8)
        self.assertEqual(r['status'],'error_or_phase_capacity_impossible')

    def test_full_family_empty_essential_still_requires_two_phases(self):
        c,d,p=case('full_family');r=call(assess,c,d,p)
        self.assertEqual(r['grammar_candidate_count'],16);self.assertEqual(r['essential_point_ids'],[])
        self.assertEqual(r['minimum_class_schedule_within_budget']['total_cost'],2)
        self.assertEqual(r['minimum_logical_observation_count'],0)
        self.assertIsNone(r['minimum_guarded_schedule_within_budget'])

    def test_exact_minimum_under_unequal_costs_and_separate_budgets(self):
        e=('b','c','d');f=('a',);cost={'a':1,'b':2,'c':3,'d':5}
        best,fit,_,_=_minimum_schedules(e,f,0,0,1,cost,5,5)
        self.assertEqual(best['total_cost'],10)
        self.assertEqual(fit['total_cost'],10)
        self.assertEqual(fit['discovery_cost'],5);self.assertEqual(fit['validation_cost'],5)
        _,fit,_,_=_minimum_schedules(e,f,0,0,1,cost,4,6)
        self.assertIsNone(fit)  # Equal total budget is insufficient when no split fits both phases.
        _,fit,_,_=_minimum_schedules(e,f,0,0,1,cost,3,7)
        self.assertIsNotNone(fit)
        self.assertEqual((fit['discovery_cost'],fit['validation_cost']),(3,7))

    def test_costs_predeclared_for_old_reserve_affect_optimum(self):
        c,d,p=cylinder(db=6,vb=6);p['point_costs']['d']=5
        r=call(assess,c,d,p)
        self.assertEqual(r['minimum_mandatory_essential_cost'],7)
        self.assertEqual(r['minimum_class_schedule_within_budget']['total_cost'],7)

    def test_filler_only_when_needed_for_empty_phase(self):
        best,fit,count,within=_minimum_schedules(('b',),('a','c','d'),0,1,1,{'a':4,'b':2,'c':1,'d':3},2,1)
        self.assertEqual(best['discovery_point_ids'],['b']);self.assertEqual(best['validation_point_ids'],['c'])
        self.assertEqual(best['total_cost'],3);self.assertEqual(best,fit);self.assertEqual((count,within),(3,1))

    def test_cannot_reduce_original_reserve_requirement(self):
        c,d,p=cylinder();p['minimum_reserved_points']=0
        with self.assertRaises(ValueError):call(assess,c,d,p)
        c,d,p=cylinder();p['minimum_reserved_points']=2
        r=call(assess,c,d,p);self.assertEqual(r['status'],'reserve_constraint_impossible')

    def test_missing_new_point_cost_and_changed_old_price_rejected(self):
        c,d,p=cylinder();del p['point_costs']['d']
        with self.assertRaises(ValueError):call(assess,c,d,p)
        c,d,p=cylinder();p['point_costs']['a']=5
        with self.assertRaises(ValueError):call(assess,c,d,p)

    def test_invalid_policy_schema_and_pin_rejected(self):
        for field,value in [('schema',True),('kind','other'),('source_contract_sha256','0'*64),('minimum_reserved_points',True)]:
            c,d,p=cylinder();p[field]=value
            with self.assertRaises(ValueError):call(assess,c,d,p)
        c,d,p=cylinder()
        with self.assertRaises(ValueError):assess(c,_digest(c),d,_digest(d),p,'0'*64)

    def test_cannot_supply_actual_observations_or_unknown_fields(self):
        for i in range(3):
            objs=list(cylinder());objs[i]['observations']={'a':0}
            with self.assertRaises(ValueError):call(assess,*objs)

    def test_policy_must_bind_current_source_design(self):
        c,d,p=cylinder();d['validation']['budget']=5
        with self.assertRaises(ValueError):call(assess,c,d,p)

    def test_guarded_template_replay_all_internal_responses(self):
        for c,d,p in [cylinder(),case('one_noisy')]:
            r=call(assess,c,d,p);t=r['affordable_class_template_for_fresh_experiment'];cc,dd=t['contract'],t['design']
            fs,points,bases=read_contract(cc,_digest(cc));fam=compile_candidates(fs,points,bases,{},cc['max_degree'],cc['max_terms'],'structured')
            ds=sorted(dd['discovery']['costs'],key=lambda x:(dd['discovery']['costs'][x],x))
            vs=sorted(dd['validation']['costs'],key=lambda x:(dd['validation']['costs'][x],x))
            for q in fam:
                table=q['predictions']
                for bits in product((0,1),repeat=len(vs)):
                    if sum(table[x]!=v for x,v in zip(vs,bits))>dd['validation']['max_errors']:continue
                    dt={'schema':1,'design_sha256':_digest(dd),'observations':[{'point':x,'observed':table[x]} for x in ds]}
                    replay=call(plan,cc,dd,dt);self.assertIsNotNone(replay['proposal'])
                    prop=replay['proposal'];vt={'schema':1,'design_sha256':replay['validation_binding_sha256'],
                                              'observations':[{'point':x,'observed':v} for x,v in zip(vs,bits)]}
                    self.assertIsNone(call(plan_validation,cc,dd,dt,prop,vt)['next_observation'])
                    pol={'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':_digest(dd),'mode':'residual_guarded'}
                    self.assertTrue(call(residual_assess,cc,dd,dt,prop,vt,pol)['conditional_membership_accepted_by_rule'])

    def test_no_mutation_and_no_claims(self):
        c,d,p=cylinder();prior=deepcopy((c,d,p));r=call(assess,c,d,p)
        self.assertEqual((c,d,p),prior);self.assertEqual(r,call(assess,c,d,p))
        for f in ('source_contract_modified','source_experiment_reopened','experiment_activated','scientific_acceptance',
                  'observations_acquired','discovery_outcomes_used','validation_outcomes_used','reserved_outcomes_used',
                  'operational_policy_changed','conditional_membership_accepted_by_rule','policy_chronology_verified',
                  'validation_independence_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            self.assertIs(r[f],False)

    def test_cli_success_failure(self):
        c,d,p=cylinder()
        with tempfile.TemporaryDirectory() as directory:
            args=[sys.executable,'-m','athenas_zero','assess-observability-requirements']
            for name,obj in [('contract',c),('design',d),('policy',p)]:
                path=Path(directory)/(name+'.json');path.write_text(json.dumps(obj));args+=['--'+name,str(path),'--'+name+'-sha256',_digest(obj)]
            q=subprocess.run(args,capture_output=True,text=True);self.assertEqual(q.returncode,0,q.stderr)
            self.assertEqual(json.loads(q.stdout)['version'],'0.2.31')
            self.assertEqual(subprocess.run(args[:-1]+['0'*64],capture_output=True).returncode,2)

    def test_family_projection_necessity_exhaustive_for_small_table(self):
        c,d,p=cylinder();r=call(assess,c,d,p)
        fs,pts,bases=read_contract(c,_digest(c));fam=compile_candidates(fs,pts,bases,{},c['max_degree'],c['max_terms'],'structured')
        known={tuple(x['predictions'][i] for i in 'abcd') for x in fam};other=set(product((0,1),repeat=4))-known
        for roles in product(range(3),repeat=4):
            for dc,vc in product((0,1),repeat=2):
                clean={i for i,role in enumerate(roles) if (role==0 and dc==0) or (role==1 and vc==0)}
                pure=not any(sum(x[i]!=y[i] for i in range(4) if roles[i]==0)<=2*dc and
                             sum(x[i]!=y[i] for i in range(4) if roles[i]==1)<=2*vc for x in known for y in other)
                self.assertEqual(pure,all('abcd'.index(x) in clean for x in r['essential_point_ids']))

if __name__=='__main__':unittest.main()
