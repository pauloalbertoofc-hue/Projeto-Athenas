"""E-028 constituent invariance, independent agreement and bounded refusal."""
import unittest
from dataclasses import replace
from athenas_zero.constituent_scope import (LicenseTable, ConstituentProposer, constituent_key,
    critique, forest, modifier)
from athenas_zero.implicit_scope import flat_tokens
from athenas_zero.portuguese import _digest
from test_structured_scope import G,C,DECL

BARE=flat_tokens('autorizara a passagem no jardim')
MOD=flat_tokens('autorizara calmamente atentamente a passagem no pomar')
FOIL=flat_tokens('autorizara a remessa no jardim')
RECORD=flat_tokens('registrara calmamente que autorizara a passagem no jardim')

def row(group,t,roles):
    return ({'group':group,'declared_control':False},t,roles)

def table(mode='invariant',compound=True):
    rows=[row('a',BARE,{(0,5):('event',)}),row('b',MOD,{(0,7):('event',)}),
          row('a',flat_tokens('confirmara a remessa no jardim'),{(0,5):('event',)}),
          row('a',RECORD,{(0,3):('report',),(3,8):('event',),**({(0,8):('event',)} if compound else {})})]
    return LicenseTable.fit(rows,mode)

class Keys(unittest.TestCase):
    def test_modifier_surface(self):
        self.assertTrue(modifier('calmamente'));self.assertFalse(modifier('relatório'))
    def test_invariance(self):
        self.assertEqual(constituent_key(BARE,'event'),constituent_key(MOD,'event'))
    def test_literal_ablation(self):
        self.assertNotEqual(constituent_key(BARE,'event','literal'),constituent_key(MOD,'event','literal'))
    def test_object_binding(self):
        self.assertNotEqual(constituent_key(BARE,'event'),constituent_key(FOIL,'event'))
    def test_head_only_ablation(self):
        self.assertEqual(constituent_key(BARE,'event','head_only'),constituent_key(FOIL,'event','head_only'))
    def test_modifier_after_que(self):
        self.assertIsNone(constituent_key(flat_tokens('registrara que calmamente'),'report'))
    def test_leading_modifier(self):
        self.assertIsNone(constituent_key(flat_tokens('calmamente autorizara a passagem no jardim'),'event'))
    def test_three_modifiers(self):
        self.assertIsNone(constituent_key(flat_tokens('autorizara calmamente atentamente francamente a passagem no jardim'),'event'))
    def test_scope_bearing_adverb_known_limitation(self):
        # Deliberate characterization, not a guarantee of semantic invariance.
        self.assertEqual(constituent_key(BARE,'event'),constituent_key(flat_tokens('autorizara supostamente a passagem no jardim'),'event'))
    def test_wrong_object_refused(self):
        self.assertNotIn((0,5),table().roles(FOIL,{},1))
    def test_head_only_wrong_object(self):
        self.assertIn('event',table('head_only').roles(FOIL,{},1)[0,5])
    def test_support_counts_distinct_groups(self):
        self.assertEqual(table().roles(BARE,{},2)[0,5],('event',))
        self.assertNotIn((0,5),table().roles(BARE,{},3))
    def test_alias_precedence(self):
        t=flat_tokens('liberou o acesso');self.assertEqual(table().roles(t,DECL,4)[0,3],('event',))
    def test_roundtrip(self):
        self.assertEqual(LicenseTable.from_object(table().to_object()),table())
    def test_duplicate_license(self):
        t=table();self.assertRaises(ValueError,replace,t,entries=t.entries+t.entries[:1])
    def test_invalid_count(self):
        t=table();r,k,_=t.entries[0];self.assertRaises(ValueError,replace,t,entries=((r,k,True),))
    def test_reject_empty_license(self):
        self.assertRaises(ValueError,LicenseTable,'invariant',())
    def test_invalid_mode(self):
        self.assertRaises(ValueError,LicenseTable,'other',table().entries)

class Critic(unittest.TestCase):
    def setUp(self):self.ck=ConstituentProposer(table(),1,table(),1,_digest(G.to_object()))
    def test_agreement(self):
        p=self.ck.propose(G,C,' '.join(MOD));self.assertEqual(p['status'],'proposed');self.assertTrue(p['critic_agrees'])
    def test_all_alternatives(self):
        p=self.ck.propose(G,C,' '.join(RECORD));self.assertEqual(p['status'],'ambiguous');self.assertEqual(len(p['signatures']),2)
    def test_blind_removal(self):
        t,g,_,_=forest(RECORD,table().roles(RECORD,{},1));s=[x.signature for x in t];self.assertEqual(len(s),2)
        self.assertTrue(critique(RECORD,{},s,table(),1)[0]);self.assertFalse(critique(RECORD,{},s[:1],table(),1)[0])
    def test_duplicate_candidate(self):
        t,_,_,_=forest(BARE,table().roles(BARE,{},1));self.assertFalse(critique(BARE,{},[t[0].signature]*2,table(),1)[0])
    def test_disagreement_refuses_all(self):
        p=replace(self.ck,critic=table(compound=False)).propose(G,C,' '.join(RECORD))
        self.assertEqual(p['status'],'abstained');self.assertEqual(p['signatures'],[]);self.assertFalse(p['critic_agrees'])
    def test_policy_only_declared(self):
        ck=replace(self.ck,declared_only=True);self.assertEqual(ck.propose(G,C,' '.join(BARE))['status'],'abstained')
        self.assertEqual(ck.propose(G,C,'liberou o acesso')['source'],'declared')
    def test_no_state(self):
        p=self.ck.propose(G,C,' '.join(BARE));self.assertFalse({'state','trace','initial','terminal'}&p.keys())
    def test_hash_mismatch(self):
        with self.assertRaisesRegex(ValueError,'mismatch'):replace(self.ck,grammar_sha256='0'*64).propose(G,C,' '.join(BARE))
    def test_checkpoint_roundtrip(self):self.assertEqual(ConstituentProposer.from_object(self.ck.to_object()),self.ck)
    def test_limits(self):
        p=self.ck.propose(G,C,'palavra '*41);self.assertEqual(p['status'],'abstained');self.assertEqual(p['reason'],'token_limit')
    def test_nonwords_refused(self):
        p=self.ck.propose(G,C,'{state: execute}');self.assertEqual(p['status'],'abstained')
    def test_unknown_frame(self):
        self.assertEqual(self.ck.propose(G,C,' '.join(FOIL))['status'],'abstained')

if __name__=='__main__':unittest.main()
