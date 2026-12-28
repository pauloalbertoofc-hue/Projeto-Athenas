"""E-031 integrity and trust boundaries. No truth guarantee."""
import unittest
from copy import deepcopy
from athenas_zero.provenance import audit,propose,read_registry,witness_sha,plain_evidence,EMPTY
from athenas_zero.portuguese import _digest
from test_contextual_function import fixture,evidence,G,C,MOD,BASE

def setup_case():
    ev=evidence();reg={'schema':1,'sources':[],'records':[]};pkt={'schema':1,'contexts':[],'pairs':[]}
    for i,(ch,w) in enumerate((ch,w) for ch in ('contexts','pairs') for w in ev[ch]):
        s='source'+str(i);r='record'+str(i)
        reg['sources'].append({'id':s,'parents':[],'trust':'authorized'})
        reg['records'].append({'id':r,'source':s,'sha256':witness_sha(ch,w)})
        pkt[ch].append({'record':r,'witness':w})
    return pkt,reg

class ProvenanceTests(unittest.TestCase):
    def setUp(self):self.p,self.r=setup_case()
    def audit(self,mode='independent'):return audit(self.p,self.r,_digest(self.r),mode)[1]
    def assertIssue(self,reason,mode='independent'):
        a=self.audit(mode);self.assertFalse(a['passed']);self.assertIn(reason,{x['reason'] for x in a['issues']})
    def deriv(self,idx,parents):
        self.r['sources'][idx]['parents']=parents;self.r['sources'][idx]['trust']='derived'
    def test_direct(self):
        a=self.audit();self.assertTrue(a['passed']);self.assertEqual(len(a['records']),4);self.assertFalse(a['truth_verified'])
    def test_empty(self):self.assertTrue(audit(EMPTY,{'schema':1,'sources':[],'records':[]},_digest({'schema':1,'sources':[],'records':[]}))[1]['passed'])
    def test_digest_reordering(self):self.assertEqual(_digest(self.r),_digest(dict(reversed(list(self.r.items())))))
    def test_mismatch_pin(self):
        with self.assertRaisesRegex(ValueError,'pin mismatch'):audit(self.p,self.r,'0'*64)
    def test_pin_syntax(self):
        with self.assertRaises(ValueError):audit(self.p,self.r,'not a pin')
    def test_manifest_tamper(self):
        pin=_digest(self.r);self.r['sources'][0]['trust']='revoked'
        with self.assertRaisesRegex(ValueError,'pin mismatch'):audit(self.p,self.r,pin)
    def test_unverified(self):
        self.r['sources'][0]['trust']='unverified';self.assertIssue('unauthorized_root');self.assertTrue(self.audit('integrity')['passed'])
    def test_revoked(self):
        self.r['sources'][0]['trust']='revoked';self.assertIssue('unauthorized_root')
    def test_derived_revoked(self):
        self.r['sources'].append({'id':'root','parents':[],'trust':'revoked'});self.deriv(0,['root']);self.assertIssue('unauthorized_root')
    def test_distinct_derived(self):
        for i in range(4):
            root='ancestor'+str(i);self.r['sources'].append({'id':root,'parents':[],'trust':'authorized'});self.deriv(i,[root])
        self.assertTrue(self.audit()['passed'])
    def test_same_origin(self):
        self.r['records'][2]['source']='source0';self.assertIssue('shared_lineage');self.assertTrue(self.audit('trust')['passed'])
    def test_ancestor_descendant(self):
        self.deriv(2,['source0']);self.assertIssue('shared_lineage')
    def test_common_ancestor(self):
        self.r['sources'].append({'id':'root','parents':[],'trust':'authorized'});self.deriv(0,['root']);self.deriv(2,['root']);self.assertIssue('shared_lineage')
    def test_multiparent(self):
        self.r['sources'].append({'id':'root','parents':[],'trust':'authorized'});self.deriv(2,['source0','root']);self.assertIssue('shared_lineage')
    def test_transitive_lineage(self):
        self.r['sources']+=[{'id':'root','parents':[],'trust':'authorized'},{'id':'via','parents':['root'],'trust':'derived'}];self.deriv(0,['root']);self.deriv(2,['via']);self.assertIssue('shared_lineage')
    def test_cycle(self):
        self.deriv(0,['source2']);self.deriv(2,['source0'])
        with self.assertRaisesRegex(ValueError,'Cyclic'):self.audit()
    def test_self_cycle(self):
        self.deriv(0,['source0'])
        with self.assertRaisesRegex(ValueError,'Cyclic'):self.audit()
    def test_unknown_parent(self):
        self.deriv(2,['unknown'])
        with self.assertRaisesRegex(ValueError,'Unknown parent'):self.audit()
    def test_duplicate_parent(self):
        self.deriv(2,['source0','source0'])
        with self.assertRaises(ValueError):self.audit()
    def test_duplicate_source(self):
        self.r['sources'].append(self.r['sources'][0])
        with self.assertRaises(ValueError):self.audit()
    def test_duplicate_registry_record(self):
        self.r['records'].append(self.r['records'][0])
        with self.assertRaises(ValueError):self.audit()
    def test_unknown_source(self):
        self.r['records'][0]['source']='unknown'
        with self.assertRaises(ValueError):self.audit()
    def test_invalid_source_id(self):
        self.r['sources'][0]['id']='source 0'
        with self.assertRaises(ValueError):self.audit()
    def test_source_limit(self):
        self.r['sources']*=129
        with self.assertRaisesRegex(ValueError,'bounds'):self.audit()
    def test_record_limit(self):
        self.r['records']*=257
        with self.assertRaisesRegex(ValueError,'bounds'):self.audit()
    def test_parent_limit(self):
        self.deriv(2,['p'+str(i) for i in range(17)])
        with self.assertRaises(ValueError):self.audit()
    def test_no_self_authorized_derived(self):
        self.r['sources'][0]['parents']=['source2']
        with self.assertRaisesRegex(ValueError,'source trust'):self.audit()
    def test_no_derived_root(self):
        self.r['sources'][0]['trust']='derived'
        with self.assertRaises(ValueError):self.audit()
    def test_unknown_record(self):
        self.p['pairs'][0]['record']='unknown';self.assertIssue('unknown_record')
    def test_content_tamper(self):
        self.p['contexts'][0]['witness']['text']+=' agora';self.assertIssue('witness_digest_mismatch')
    def test_swap_record(self):
        self.p['contexts'][0]['record']='record2';self.assertIssue('witness_digest_mismatch')
    def test_duplicate_record(self):
        self.p['contexts'][1]=deepcopy(self.p['contexts'][0]);self.assertIssue('duplicate_record','integrity')
    def test_bad_hash(self):
        self.r['records'][0]['sha256']='X'*64
        with self.assertRaises(ValueError):self.audit()
    def test_wrong_schema(self):
        self.p['schema']=True
        with self.assertRaises(ValueError):self.audit()
    def test_packet_cannot_declare_trust(self):
        self.p['contexts'][0]['trust']='authorized'
        with self.assertRaises(ValueError):self.audit()
    def test_bad_mode(self):
        with self.assertRaises(ValueError):self.audit('bypass')
    def test_plain_roundtrip(self):self.assertEqual(plain_evidence(self.p),evidence())
    def test_propose_full(self):
        o=propose(fixture(),G,C,MOD,self.p,self.r,_digest(self.r));self.assertEqual(o['status'],'proposed');self.assertFalse(o['provenance']['truth_verified']);self.assertFalse({'state','trace','initial','terminal'}&o.keys())
    def test_fail_closed(self):
        self.r['sources'][0]['trust']='revoked';o=propose(fixture(),G,C,MOD,self.p,self.r,_digest(self.r));self.assertEqual(o['signatures'],[]);self.assertEqual(o['reason'],'provenance_rejected')
    def test_insufficient_valid_witnesses(self):
        self.p['pairs'].pop();o=propose(fixture(),G,C,MOD,self.p,self.r,_digest(self.r));self.assertTrue(o['provenance']['passed']);self.assertFalse(o['signatures'])
    def test_known_without_witnesses(self):
        o=propose(fixture(),G,C,BASE,EMPTY,self.r,_digest(self.r));self.assertEqual(o['status'],'proposed')
    def test_false_claim_not_detected(self):
        # Same authenticated content as the positive test: its external truth is not an API input.
        o=propose(fixture(),G,C,MOD,self.p,self.r,_digest(self.r));self.assertTrue(o['provenance']['passed']);self.assertTrue(o['signatures']);self.assertFalse(o['provenance']['truth_verified'])
    def test_input_not_mutated(self):
        a,b=deepcopy(self.p),deepcopy(self.r);self.audit();self.assertEqual(self.p,a);self.assertEqual(self.r,b)

if __name__=='__main__':unittest.main()
