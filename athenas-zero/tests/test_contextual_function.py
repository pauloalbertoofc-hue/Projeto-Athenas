"""E-030 evidence bounds, masked cues, alignment, abstention, leakage boundaries."""
import unittest
from dataclasses import replace
from athenas_zero.contextual_function import (ContextModel,ContextualFunctionProposer,mask_context,context_evidence,pair_evidence,validate_evidence,augment)
from athenas_zero.functional_scope import ModifierLexicon,fit_table,functional_key
from athenas_zero.implicit_scope import flat_tokens
from athenas_zero.portuguese import _digest
from test_structured_scope import G,C

def tok(s):return flat_tokens(s)
BASE='autorizara a passagem no jardim';MOD='autorizara suavemente a passagem no jardim'
EMPTY={'schema':1,'contexts':[],'pairs':[]}
CL={'neutral':('maneira','ritmo'),'possible':('dúvida','chance'),'negate':('negação','ausência'),'other':('dever','obrigação')}

def context_model():
    rows=[]
    for k,(a,b) in CL.items():
        for w in ('teste','exemplo'):
            for f in ('a nota com {w} cita {a} e {b}','o relato para {w} contém {b} e {a}'):
                rows.append({'word':w,'text':f.format(w=w,a=a,b=b),'label':k})
    return ContextModel.fit(rows)
def lex():return ModifierLexicon(tuple(sorted((('atentamente','neutral',3),('cuidadosamente','neutral',3),('supostamente','possible',3),('hipoteticamente','possible',3),('jamais','negate',3),('nunca','negate',3),('necessariamente','other',3),('obrigatoriamente','other',3)))))
def evidence(w='suavemente',ck='neutral',pk='neutral'):
    a,b=CL[ck];anchors={'neutral':('atentamente','cuidadosamente'),'possible':('supostamente','hipoteticamente'),'negate':('jamais','nunca'),'other':('necessariamente','obrigatoriamente')}[pk]
    return {'schema':1,'contexts':[{'word':w,'text':f'a frase {w} trata de {a} e {b}'},{'word':w,'text':f'o registro {w} menciona {b} com {a}'}],
        'pairs':[{'word':w,'source':f'ele falou {w} sobre a pasta','reference':f'ele falou {anchors[0]} sobre a pasta'},
                 {'word':w,'source':f'ela escreveu {w} no livro','reference':f'ela escreveu {anchors[1]} no livro'}]}
def fixture():
    l=lex();rr=[]
    for i,s,rs in [(0,BASE,{(0,5):('event',)}),(1,'autorizara atentamente a passagem no jardim',{(0,6):('event',)}),
                   (2,'supostamente '+BASE,{(0,1):('possible',),(1,6):('event',)}),(3,'jamais '+BASE,{(0,1):('negate',),(1,6):('event',)}),
                   (4,'registrara que '+BASE,{(0,2):('report',),(2,7):('event',),(0,7):('event',)})]:
        rr.append(({'group':str(i),'declared_control':False},tok(s),rs))
    table=fit_table(rr,lambda w,r:functional_key(w,r,l),'invariant')
    return ContextualFunctionProposer(context_model(),l,l,table,table,.6,1,1,1,_digest(G.to_object()))

class ContextTests(unittest.TestCase):
    def test_mask_word(self):self.assertEqual(mask_context('novo','a nota novo indica ritmo'),('a','nota','@word','indica','ritmo'))
    def test_mask_requires_exactly_one_occurrence(self):
        for s in ('sem palavra','novo e novo'):
            with self.assertRaises(ValueError):mask_context('novo',s)
    def test_masked_identity(self):self.assertEqual(mask_context('novo','a nota novo indica ritmo'),mask_context('outra','a nota outra indica ritmo'))
    def test_two_distinct_cues(self):self.assertEqual(context_model().classify('novo','a frase novo indica maneira e ritmo',.6)[0],'neutral')
    def test_other_class(self):self.assertEqual(context_model().classify('novo','a frase novo indica dever e obrigação',.6)[0],'other')
    def test_insufficient_cues(self):self.assertIsNone(context_model().classify('novo','a frase novo indica ritmo',.6)[0])
    def test_unrelated_cues_abstain(self):self.assertIsNone(context_model().classify('novo','a frase novo contém vidro',.6)[0])
    def test_never_label_from_word(self):
        m=context_model();self.assertEqual(m.classify('suavemente','a nota suavemente indica dúvida e chance',.6),m.classify('supostamente','a nota supostamente indica dúvida e chance',.6))
    def test_model_roundtrip(self):self.assertEqual(ContextModel.from_object(context_model().to_object()),context_model())
    def test_context_duplicate_mask_does_not_increase_documents(self):
        rows=[{'word':'x','text':f'x {a} {b}','label':k} for k,(a,b) in CL.items()]
        self.assertEqual(ContextModel.fit(rows),ContextModel.fit(rows+rows))
    def test_conflicting_label_fit(self):
        rows=[{'word':'x','text':'x dúvida chance','label':'possible'},{'word':'y','text':'y dúvida chance','label':'neutral'}]
        with self.assertRaises(ValueError):ContextModel.fit(rows)
    def test_agreeing_contexts(self):
        e=evidence();self.assertEqual(context_evidence('suavemente',e['contexts'],context_model(),.6,tok(MOD))[0],'neutral')
    def test_duplicate_witness_no_support(self):
        e=evidence();self.assertIsNone(context_evidence('suavemente',e['contexts'][:1]*2,context_model(),.6,tok(MOD))[0])
    def test_conflicting_contexts(self):
        e=evidence();e['contexts'][1]=evidence(ck='possible')['contexts'][1];self.assertIsNone(context_evidence('suavemente',e['contexts'],context_model(),.6,tok(MOD))[0])
    def test_reused_target_context(self):
        e=evidence();e['contexts'][0]={'word':'suavemente','text':MOD};self.assertEqual(context_evidence('suavemente',e['contexts'],context_model(),.6,tok(MOD))[1],'target_reused')

class PairTests(unittest.TestCase):
    def test_aligned(self):self.assertEqual(pair_evidence('suavemente',evidence()['pairs'],lex(),1,tok(MOD))[0],'neutral')
    def test_duplicate_pair(self):self.assertIsNone(pair_evidence('suavemente',evidence()['pairs'][:1]*2,lex(),1,tok(MOD))[0])
    def test_same_anchor(self):
        e=evidence();e['pairs'][1]['reference']='ela escreveu atentamente no livro';self.assertIsNone(pair_evidence('suavemente',e['pairs'],lex(),1,tok(MOD))[0])
    def test_unaligned(self):
        e=evidence();e['pairs'][0]['reference']='ele falou atentamente sobre o livro';self.assertEqual(pair_evidence('suavemente',e['pairs'],lex(),1,tok(MOD))[1],'unaligned_pair')
    def test_conflicting_anchor(self):
        e=evidence();e['pairs'][1]=evidence(pk='possible')['pairs'][1];self.assertEqual(pair_evidence('suavemente',e['pairs'],lex(),1,tok(MOD))[1],'pair_conflict')
    def test_unknown_anchor(self):
        e=evidence();e['pairs'][0]['reference']='ele falou desconhecidamente sobre a pasta';self.assertEqual(pair_evidence('suavemente',e['pairs'],lex(),1,tok(MOD))[1],'unknown_anchor')
    def test_target_pair_refused(self):
        e=evidence();e['pairs'][0]={'word':'suavemente','source':MOD,'reference':'autorizara atentamente a passagem no jardim'};self.assertEqual(pair_evidence('suavemente',e['pairs'],lex(),1,tok(MOD))[1],'target_reused')
    def test_schema_rejects_labels(self):
        e=evidence();e['contexts'][0]['label']='neutral';self.assertRaises(ValueError,validate_evidence,e)
    def test_max_witnesses(self):
        e=evidence();e['contexts']*=33;self.assertRaises(ValueError,validate_evidence,e)

class ProposalTests(unittest.TestCase):
    def setUp(self):self.ck=fixture()
    def test_unknown_with_both(self):
        p=self.ck.propose(G,C,MOD,evidence());self.assertEqual(p['status'],'proposed');self.assertTrue(p['critic_agrees'])
    def test_unknown_without_both(self):self.assertEqual(self.ck.propose(G,C,MOD,EMPTY)['status'],'abstained')
    def test_context_only_refuses_consensus(self):
        e=evidence();e['pairs']=[];self.assertEqual(self.ck.propose(G,C,MOD,e)['reason'],'evidence_disagreement')
    def test_pair_only_refuses_consensus(self):
        e=evidence();e['contexts']=[];self.assertEqual(self.ck.propose(G,C,MOD,e)['reason'],'evidence_disagreement')
    def test_conflicting_classes_refused(self):self.assertEqual(self.ck.propose(G,C,MOD,evidence(pk='possible'))['status'],'abstained')
    def test_explicit_modal_prefix(self):
        p=self.ck.propose(G,C,'supostamente '+BASE,EMPTY);self.assertTrue(p['signatures'][0].startswith('possible:'))
    def test_unknown_modal_prefix(self):
        p=self.ck.propose(G,C,'plausivelmente '+BASE,evidence('plausivelmente','possible','possible'));self.assertTrue(p['signatures'][0].startswith('possible:'))
    def test_unknown_modal_inside_refused(self):self.assertEqual(self.ck.propose(G,C,'autorizara plausivelmente a passagem no jardim',evidence('plausivelmente','possible','possible'))['status'],'abstained')
    def test_no_persistent_learning(self):
        before=self.ck.to_object();self.ck.propose(G,C,MOD,evidence());self.assertEqual(self.ck.to_object(),before);self.assertEqual(self.ck.propose(G,C,MOD,EMPTY)['status'],'abstained')
    def test_joint_misinformation_limitation(self):
        # Two internally consistent claims do not establish the true lexical function.
        p=self.ck.propose(G,C,'autorizara compulsoriamente a passagem no jardim',evidence('compulsoriamente'));self.assertEqual(p['status'],'proposed')
    def test_known_cannot_be_overwritten(self):
        p=self.ck.propose(G,C,'supostamente '+BASE,evidence('supostamente','neutral','neutral'));self.assertEqual(p['reason'],'contradictory_known_function')
    def test_ambiguity_preserved(self):self.assertEqual(self.ck.propose(G,C,'registrara que '+BASE,EMPTY)['status'],'ambiguous')
    def test_no_state(self):self.assertFalse({'state','trace','initial','terminal'}&self.ck.propose(G,C,MOD,evidence()).keys())
    def test_checkpoint_roundtrip(self):self.assertEqual(ContextualFunctionProposer.from_object(self.ck.to_object()),self.ck)
    def test_bad_grammar_hash(self):
        with self.assertRaisesRegex(ValueError,'mismatch'):replace(self.ck,grammar_sha256='0'*64).propose(G,C,BASE,EMPTY)
    def test_declared_route(self):self.assertEqual(self.ck.propose(G,C,'liberou o acesso',EMPTY)['source'],'declared')
    def test_limit(self):self.assertEqual(self.ck.propose(G,C,'palavra '*41,EMPTY)['reason'],'token_limit')
    def test_needs_evidence(self):self.assertIn('suavemente',self.ck.propose(G,C,MOD,EMPTY)['needs_evidence'])

if __name__=='__main__':unittest.main()
