"""Acceptance tests AT-01 to AT-11 plus unit tests. Run: python3 -m unittest discover -s tests -v"""
import contextlib, csv, io, json, sqlite3, socket, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from factorytrace import bench, cli, consensus, crypto, merkle, peers, workflow
from factorytrace.ledger import Ledger, audit_records
from factorytrace.workflow import Rejected
DOC = 'a' * 64

class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='ft_test_'); self.led = Ledger.init(Path(self.tmp.name) / 'home')
    def tearDown(self): self.led.close(); self.tmp.cleanup()
    def refused(self, text, fn):
        n = self.led.count(); head = self.led.head()
        with self.assertRaisesRegex(Rejected, text): fn()
        self.assertEqual((n, head), (self.led.count(), self.led.head()), 'a refused request changed the ledger')
    def approved(self, lot='LOT-1', cert='CERT-1'):
        self.led.submit('MFG-A-01', 'BATCH_CREATED', lot); self.led.submit('QC-A-01', 'QC_APPROVED', lot, cert_id=cert, document_hash=DOC)
    def rehash(self, rows):
        """Attacker without private keys recomputes every digest and link."""
        prev = '0' * 64
        for i, r in enumerate(rows):
            r.update(seq=i, prev_hash=prev); r['event_hash'] = crypto.hash_obj({k: v for k, v in r.items() if k != 'event_hash'}); prev = r['event_hash']
        return rows

class Acceptance(Base):
    def test_AT01_register(self):
        self.led.submit('MFG-A-01', 'BATCH_CREATED', 'LOT-1'); self.assertEqual(self.led.view('LOT-1')['state'], 'CREATED')
    def test_AT02_authorized_approval(self):
        self.approved(); self.assertEqual(self.led.view('LOT-1')['state'], 'QC_APPROVED'); self.assertTrue(self.led.audit()[0])
    def test_AT03_logistics_cannot_approve(self):
        self.led.submit('MFG-A-01', 'BATCH_CREATED', 'LOT-1')
        self.refused('not permitted', lambda: self.led.submit('LOG-A-01', 'QC_APPROVED', 'LOT-1', cert_id='C', document_hash=DOC))
        self.assertEqual(self.led.view('LOT-1')['state'], 'CREATED')
    def test_AT04_dispatch_without_approval(self):
        self.led.submit('MFG-A-01', 'BATCH_CREATED', 'LOT-1'); self.refused('not allowed', lambda: self.led.submit('LOG-A-01', 'DISPATCHED', 'LOT-1'))
    def test_AT05_full_trace(self):
        self.approved(); self.led.submit('LOG-A-01', 'DISPATCHED', 'LOT-1'); self.led.submit('LOG-A-01', 'RECEIVED', 'LOT-1')
        self.assertEqual([r['action']['event_type'] for r in self.led.records('LOT-1')], ['BATCH_CREATED', 'QC_APPROVED', 'DISPATCHED', 'RECEIVED'])
        self.assertEqual(self.led.view('LOT-1')['state'], 'RECEIVED')
    def test_AT06_tamper_detected(self):
        self.approved(); rows = self.led.records(); rows[1]['action']['batch_id'] = 'LOT-X'
        ok, msg = audit_records(rows, self.led.policy, self.led.home); self.assertFalse(ok); self.assertIn('content changed', msg)
    def test_AT06_broken_link_detected(self):
        self.approved(); rows = self.led.records(); rows[2]['prev_hash'] = 'f' * 64
        rows[2]['event_hash'] = crypto.hash_obj({k: v for k, v in rows[2].items() if k != 'event_hash'})
        ok, msg = audit_records(rows, self.led.policy, self.led.home); self.assertFalse(ok); self.assertIn('broken link', msg)
    def test_AT07_replay(self):
        a = self.led.make_action('MFG-A-01', 'BATCH_CREATED', 'LOT-1'); s = self.led.sign(a); self.led.append(a, s)
        self.refused('replay', lambda: self.led.append(a, s))
    def test_AT08_payload_changed_after_signing(self):
        a = self.led.make_action('MFG-A-01', 'BATCH_CREATED', 'LOT-1'); s = self.led.sign(a)
        self.refused('invalid signature', lambda: self.led.append(dict(a, batch_id='LOT-2'), s))
    def test_AT09_revocation(self):
        self.approved(); self.assertTrue(self.led.certificate('CERT-1')['valid'])
        self.led.submit('QC-A-01', 'CERT_REVOKED', 'LOT-1', cert_id='CERT-1'); self.assertFalse(self.led.certificate('CERT-1')['valid'])
        self.refused('certificate is REVOKED', lambda: self.led.submit('LOG-A-01', 'DISPATCHED', 'LOT-1'))
    def test_AT10_three_nodes_agree(self):
        self.approved(); nodes = peers.make_network(self.led.policy, self.led.home); c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); c.bind(('127.0.0.1', 0))
        try:
            for r in self.led.records(): self.assertIsNotNone(peers.deliver(c, r, nodes[r['seq'] % 3])); peers.settle(nodes)
            for n in nodes: self.assertEqual([n.store[k] for k in sorted(n.store)], self.led.records())
        finally:
            c.close(); [n.close() for n in nodes]
    def test_AT11_benchmark_writes_evidence(self):
        out = Path(self.tmp.name) / 'ev'
        with contextlib.redirect_stdout(io.StringIO()): bench.run(out, sizes=(8, 12))
        rows = csv.DictReader((out / 'benchmark.csv').read_text().splitlines())
        self.assertEqual([r['events'] for r in rows], ['8', '12']); self.assertTrue((out / 'benchmark_environment.txt').exists())

class Security(Base):
    def test_wrong_private_key(self):
        a = self.led.make_action('QC-A-01', 'QC_APPROVED', 'L', cert_id='C', document_hash=DOC)
        self.refused('invalid signature', lambda: self.led.append(a, self.led.sign(a, 'LOG-A-01')))
    def test_unknown_identity(self):
        a = self.led.make_action('EVE-01', 'BATCH_CREATED', 'L'); self.refused('unknown key', lambda: self.led.append(a, '00'))
    def test_auditor_is_read_only(self):
        self.refused('not permitted', lambda: self.led.submit('AUD-A-01', 'BATCH_CREATED', 'L'))
    def test_rehashed_forgery_fails_on_signature(self):
        self.approved(); rows = self.led.records(); rows[1]['action']['note'] = 'forged'
        ok, msg = audit_records(self.rehash(rows), self.led.policy, self.led.home); self.assertFalse(ok); self.assertIn('signature invalid', msg)
    def test_reordering_detected(self):
        self.approved(); rows = self.led.records(); rows[1], rows[2] = rows[2], rows[1]
        self.assertFalse(audit_records(self.rehash(rows), self.led.policy, self.led.home)[0])
    def test_truncation_needs_external_anchor(self):
        self.approved(); head = self.led.head(); rows = self.led.records()[:-1]
        self.assertTrue(audit_records(rows, self.led.policy, self.led.home)[0], 'known limitation')
        self.assertFalse(audit_records(rows, self.led.policy, self.led.home, head)[0])
    def test_database_blocks_update_and_delete(self):
        for sql in ("UPDATE events SET batch_id='X'", 'DELETE FROM events'):
            with self.assertRaises(sqlite3.DatabaseError): self.led.con.execute(sql)
    def test_swapped_policy_detected(self):
        p = json.loads(json.dumps(self.led.policy)); p['LOG-A-01']['role'] = 'quality_officer'
        self.assertFalse(audit_records(self.led.records(), p, self.led.home)[0])

class Units(Base):
    def test_recall_keeps_history_and_blocks_repeat(self):
        self.approved(); self.led.submit('MFG-A-01', 'RECALLED', 'LOT-1'); self.assertEqual(len(self.led.records('LOT-1')), 3)
        self.refused('not allowed', lambda: self.led.submit('MFG-A-01', 'RECALLED', 'LOT-1'))
    def test_qc_rejection_blocks_dispatch(self):
        self.led.submit('MFG-A-01', 'BATCH_CREATED', 'L'); self.led.submit('QC-A-01', 'QC_REJECTED', 'L')
        self.refused('not allowed', lambda: self.led.submit('LOG-A-01', 'DISPATCHED', 'L'))
    def test_certificate_id_is_unique(self):
        self.approved(); self.led.submit('MFG-A-01', 'BATCH_CREATED', 'LOT-2')
        self.refused('already used', lambda: self.led.submit('QC-A-01', 'QC_APPROVED', 'LOT-2', cert_id='CERT-1', document_hash=DOC))
    def test_modified_document_warning(self):
        f = Path(self.tmp.name) / 'r.txt'; f.write_text('pass'); self.led.submit('MFG-A-01', 'BATCH_CREATED', 'L')
        self.led.submit('QC-A-01', 'QC_APPROVED', 'L', cert_id='C', document_hash=crypto.hash_file(f)); self.assertTrue(self.led.certificate('C', f)['valid'])
        f.write_text('pass '); self.assertIn('modified', self.led.certificate('C', f)['reason'])
    def test_merkle_root_and_proofs(self):
        for n in (1, 2, 3, 4, 7):
            L = [crypto.sha256(str(i).encode()) for i in range(n)]; r = merkle.root(L)
            for i in range(n): self.assertTrue(merkle.check(L[i], merkle.proof(L, i), r)); self.assertFalse(merkle.check('0'*64, merkle.proof(L, i), r))
    def test_canonical_hash_ignores_key_order(self): self.assertEqual(crypto.hash_obj({'a': 1, 'b': 2}), crypto.hash_obj({'b': 2, 'a': 1}))
    def test_pow_and_pos_models(self):
        self.assertTrue(consensus.mine({'x': 1}, 2)[1].startswith('00'))
        rows = consensus.pos_table(10000); self.assertTrue(all(abs(r['expected'] - r['measured']) < 3 for r in rows))
    def test_sample_data_and_no_private_text_in_ledger(self):
        cli.load_sample(self.led); rows = self.led.records()[1:]
        self.assertGreaterEqual(len({r['action']['batch_id'] for r in rows}), 10); self.assertGreaterEqual(sum(r['action']['event_type'] == 'QC_APPROVED' for r in rows), 5)
        self.assertNotIn('Hardness', json.dumps(rows)); self.assertTrue(self.led.audit()[0])
    def test_cli_errors_are_clean(self):
        with contextlib.redirect_stderr(io.StringIO()) as err: self.assertEqual(cli.main(['--home', self.tmp.name + '/none', 'audit']), 2)
        self.assertIn('Run init first', err.getvalue())

if __name__ == '__main__': unittest.main(verbosity=2)
