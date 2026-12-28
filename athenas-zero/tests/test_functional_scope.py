"""E-029 modifier evidence, explicit scope and distinct literal criticism."""
import unittest
from dataclasses import replace
from athenas_zero.functional_scope import (ModifierLexicon,FunctionalScopeProposer,functional_key,literal_key,fit_table,
    functional_roles,literal_roles,compare_forest)
from athenas_zero.constituent_scope import forest
from athenas_zero.implicit_scope import flat_tokens
from athenas_zero.portuguese import _digest
from test_structured_scope import G,C,DECL

def tok(s):return flat_tokens(s)
BASE=tok('autorizara a passagem no jardim');NEUTRAL=tok('autorizara atentamente a passagem no jardim')
EXPLICIT=tok('supostamente autorizara a passagem no jardim');INTERNAL=tok('autorizara supostamente a passagem no jardim')

def lex():return ModifierLexicon(tuple(sorted((('atentamente','neutral',3),('atenciosamente','neutral',3),('supostamente','possible',3),('jamais','negate',3),('necessariamente','other',3)))))

def row(id,t,g,mods=()):return ({'group':id,'declared_control':False,'modifiers':list(mods)},t,g)
def fixture():
    rows=[row('a',BASE,{(0,5):('event',)}),row('a',NEUTRAL,{(0,6):('event',)},[(1,'neutral')]),
          row('b',EXPLICIT,{(0,1):('possible',),(1,6):('event',)},[(0,'possible')]),
          row('c',tok('jamais autorizara a passagem no jardim'),{(0,1):('negate',),(1,6):('event',)},[(0,'negate')]),
          row('d',tok('registrara que autorizara a passagem no jardim'),{(0,2):('report',),(2,7):('event',),(0,7):('event',)})]
    l=lex();g=fit_table(rows,lambda w,r:functional_key(w,r,l),'invariant');c=fit_table(rows,literal_key,'literal')
    return FunctionalScopeProposer(l,g,c,'prefix',1,1,1,_digest(G.to_object()))

class LexiconTests(unittest.TestCase):
    def test_exact_neutral(self):self.assertEqual(lex().classify('atentamente'),('neutral','exact'))
    def test_exact_possible(self):self.assertEqual(lex().classify('supostamente'),('possible','exact'))
    def test_other(self):self.assertEqual(lex().classify('necessariamente'),('other','exact'))
    def test_unknown_suffix_abstains(self):self.assertEqual(lex().classify('fantasticamente')[0],'unknown')
    def test_unmarked_word(self):self.assertEqual(lex().classify('passagem')[0],'unmarked')
    def test_unseen_exact_refuses(self):self.assertEqual(lex().classify('atentivamente','exact')[0],'unknown')
    def test_prefix_requires_two_surfaces(self):self.assertEqual(lex().classify('atentivamente','prefix'),('neutral','prefix'))
    def test_single_prefix_abstains(self):self.assertEqual(lex().classify('supostissimamente','prefix')[0],'unknown')
    def test_conflict(self):
        l=ModifierLexicon(tuple(sorted(lex().entries+(('atentamente','possible',1),))))
        self.assertEqual(l.classify('atentamente')[0],'unknown');self.assertEqual(l.classify('atentivamente','prefix')[0],'unknown')
    def test_support_threshold(self):self.assertEqual(lex().classify('atentamente','exact',4)[0],'unknown')
    def test_family_count_not_occurrences(self):
        r=row('a',NEUTRAL,{(0,6):('event',)},[(1,'neutral')]);l=ModifierLexicon.fit([r,r]);self.assertEqual(l.entries,(('atentamente','neutral',1),))
    def test_serialization(self):self.assertEqual(ModifierLexicon.from_object(lex().to_object()),lex())
    def test_invalid_count(self):
        with self.assertRaises(ValueError):ModifierLexicon((('atentamente','neutral',True),))
    def test_duplicate_entries(self):
        with self.assertRaises(ValueError):ModifierLexicon(lex().entries+lex().entries[:1])

class KeyTests(unittest.TestCase):
    def test_neutral_reduced(self):self.assertEqual(functional_key(BASE,'event',lex()),functional_key(NEUTRAL,'event',lex()))
    def test_possible_not_erased(self):self.assertIsNone(functional_key(INTERNAL,'event',lex()))
    def test_explicit_possible_role(self):self.assertEqual(functional_key(('supostamente',),'possible',lex()),('@function:possible',))
    def test_possible_cannot_be_negation(self):self.assertIsNone(functional_key(('supostamente',),'negate',lex()))
    def test_negative_inside_refused(self):self.assertIsNone(functional_key(tok('autorizara jamais a passagem no jardim'),'event',lex()))
    def test_other_refused(self):self.assertIsNone(functional_key(tok('autorizara necessariamente a passagem no jardim'),'event',lex()))
    def test_neutral_after_article_refused(self):self.assertIsNone(functional_key(tok('autorizara a atentamente passagem no jardim'),'event',lex()))
    def test_three_modifiers_refused(self):self.assertIsNone(functional_key(tok('autorizara atentamente atentamente atentamente a passagem no jardim'),'event',lex()))
    def test_object_binding_preserved(self):self.assertNotEqual(functional_key(BASE,'event',lex()),functional_key(tok('autorizara a remessa no jardim'),'event',lex()))
    def test_literal_retains_modifier(self):self.assertNotEqual(literal_key(BASE,'event'),literal_key(NEUTRAL,'event'))
    def test_literal_retains_explicit_word(self):self.assertEqual(literal_key(('supostamente',),'possible'),('@surface:supostamente',))

class ProposerTests(unittest.TestCase):
    def setUp(self):self.ck=fixture()
    def prop(self,t):return self.ck.propose(G,C,' '.join(t))
    def test_prefix_scope(self):
        p=self.prop(EXPLICIT);self.assertEqual(p['status'],'proposed');self.assertTrue(p['signatures'][0].startswith('possible:'));self.assertTrue(p['critic_agrees'])
    def test_neutral_scope(self):self.assertTrue(self.prop(NEUTRAL)['signatures'][0].startswith('event:'))
    def test_internal_scope_refused(self):self.assertEqual(self.prop(INTERNAL)['status'],'abstained')
    def test_prefix_probe_not_certificate(self):
        t=tok('autorizara atentivamente a passagem no jardim');p=self.prop(t);self.assertEqual(p['status'],'abstained');self.assertFalse(p['critic_agrees']);self.assertEqual(p['modifier_evidence'][0]['source'],'prefix')
    def test_literal_not_received_classes(self):
        t=tok('autorizara atentivamente a passagem no jardim');self.assertNotIn((0,6),literal_roles(t,{},self.ck.critic,1))
    def test_no_state(self):self.assertFalse({'state','trace','initial','terminal'}&self.prop(EXPLICIT).keys())
    def test_ambiguity_preserved(self):
        p=self.prop(tok('registrara que autorizara a passagem no jardim'));self.assertEqual(p['status'],'ambiguous');self.assertEqual(len(p['signatures']),2)
    def test_removed_signature(self):
        t=tok('registrara que autorizara a passagem no jardim');p=self.prop(t);self.assertFalse(compare_forest(t,DECL,p['signatures'][:1],self.ck.critic,1)[0])
    def test_declared_priority(self):self.assertEqual(self.prop(tok('liberou o acesso'))['source'],'declared')
    def test_roundtrip(self):self.assertEqual(FunctionalScopeProposer.from_object(self.ck.to_object()),self.ck)
    def test_bad_hash(self):
        with self.assertRaisesRegex(ValueError,'mismatch'):replace(self.ck,grammar_sha256='0'*64).propose(G,C,' '.join(BASE))
    def test_bounds(self):self.assertEqual(self.ck.propose(G,C,'palavra '*41)['reason'],'token_limit')
    def test_wrong_object(self):self.assertEqual(self.prop(tok('autorizara a remessa no jardim'))['status'],'abstained')

if __name__=='__main__':unittest.main()
