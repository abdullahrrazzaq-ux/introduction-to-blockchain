"""Append-only, hash-linked, signed event ledger in SQLite (weeks 1, 2, 7, 9, 12)."""
import json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from . import crypto, merkle, workflow
from .workflow import Rejected

ZERO = '0' * 64
ACTION_FIELDS = {'nonce', 'batch_id', 'event_type', 'actor_key_id', 'document_hash', 'cert_id', 'timestamp_utc', 'note'}
ACTORS = {'MFG-A-01': 'manufacturer', 'QC-A-01': 'quality_officer', 'LOG-A-01': 'logistics', 'AUD-A-01': 'auditor'}
SCHEMA = """
CREATE TABLE events(
  seq INTEGER PRIMARY KEY, event_id TEXT UNIQUE NOT NULL, nonce TEXT UNIQUE NOT NULL,
  batch_id TEXT NOT NULL, cert_id TEXT, event_hash TEXT NOT NULL, prev_hash TEXT NOT NULL, record TEXT NOT NULL);
CREATE INDEX by_batch ON events(batch_id);
CREATE INDEX by_cert ON events(cert_id);
CREATE TRIGGER no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'ledger is append-only'); END;
CREATE TRIGGER no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'ledger is append-only'); END;
"""

def now(): return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

class Ledger:
    """home/ holds ledger.sqlite, policy.json, public/ and private/ keys, and offchain/ documents."""
    def __init__(self, home):
        self.home = Path(home); self.db = self.home / 'ledger.sqlite'
        if not self.db.exists(): raise Rejected(f'no ledger in {self.home}. Run init first')
        self.policy = json.loads((self.home / 'policy.json').read_text())
        self.con = sqlite3.connect(self.db, isolation_level=None)

    @classmethod
    def init(cls, home, actors=None):
        home = Path(home)
        if (home / 'ledger.sqlite').exists(): raise Rejected(f'{home} already has a ledger, refusing to overwrite')
        for d in ('public', 'private', 'offchain'): (home / d).mkdir(parents=True, exist_ok=True)
        actors = actors or ACTORS; policy = {}
        for key_id, role in actors.items():
            crypto.generate_key(home / 'private' / f'{key_id}.pem', home / 'public' / f'{key_id}.pem')
            policy[key_id] = {'role': role, 'public_key': f'public/{key_id}.pem',
                              'key_sha256': crypto.hash_file(home / 'public' / f'{key_id}.pem')}
        (home / 'policy.json').write_text(json.dumps(policy, indent=2))
        con = sqlite3.connect(home / 'ledger.sqlite'); con.executescript(SCHEMA)
        genesis = {'seq': 0, 'event_id': 'evt-000000', 'prev_hash': ZERO, 'signature': '',
                   'action': {'event_type': 'GENESIS', 'policy_hash': crypto.hash_obj(policy), 'timestamp_utc': now()}}
        genesis['event_hash'] = crypto.hash_obj(genesis)
        con.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?)',
                    (0, 'evt-000000', 'genesis', '', None, genesis['event_hash'], ZERO, json.dumps(genesis)))
        con.commit(); con.close()
        return cls(home)

    def close(self): self.con.close()

    # ---------- building and signing a request ----------
    def make_action(self, actor, event_type, batch_id, nonce=None, document_hash=None, cert_id=None, note='', timestamp=None):
        import uuid
        return {'nonce': nonce or uuid.uuid4().hex, 'batch_id': batch_id, 'event_type': event_type, 'actor_key_id': actor,
                'document_hash': document_hash, 'cert_id': cert_id, 'timestamp_utc': timestamp or now(), 'note': note}

    def sign(self, action, actor=None):
        key = self.home / 'private' / f"{actor or action['actor_key_id']}.pem"
        if not key.exists(): raise Rejected(f'no private key for {key.stem}')
        return crypto.sign(action, key)

    # ---------- the only write path ----------
    def append(self, action, signature):
        """Every check happens before the insert. A rejected request leaves the ledger unchanged."""
        self._check_shape(action)
        self._check_identity(action, signature)
        self.con.execute('BEGIN IMMEDIATE')
        try:
            if self.con.execute('SELECT 1 FROM events WHERE nonce=?', (action['nonce'],)).fetchone():
                raise Rejected('replay: this nonce was already accepted')
            if action['event_type'] == 'QC_APPROVED' and self.con.execute('SELECT 1 FROM events WHERE cert_id=?', (action['cert_id'],)).fetchone():
                raise Rejected('certificate id already used')
            workflow.step(self.view(action['batch_id']), action)
            seq, prev = self.con.execute('SELECT seq,event_hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
            rec = {'seq': seq + 1, 'event_id': f'evt-{seq+1:06}', 'prev_hash': prev, 'action': action, 'signature': signature}
            rec['event_hash'] = crypto.hash_obj(rec)
            self.con.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?)',
                             (rec['seq'], rec['event_id'], action['nonce'], action['batch_id'], action['cert_id'], rec['event_hash'], prev, json.dumps(rec)))
            self.con.execute('COMMIT')
            return rec
        except BaseException:
            self.con.execute('ROLLBACK'); raise

    def submit(self, actor, event_type, batch_id, **kw):
        action = self.make_action(actor, event_type, batch_id, **kw)
        return self.append(action, self.sign(action))

    def _check_shape(self, action):
        if not isinstance(action, dict) or set(action) != ACTION_FIELDS: raise Rejected('request has missing or unexpected fields')
        for f in ('nonce', 'batch_id', 'event_type', 'actor_key_id', 'timestamp_utc'):
            if not isinstance(action[f], str) or not action[f]: raise Rejected(f'field {f} must be non-empty text')

    def _check_identity(self, action, signature):
        entry = self.policy.get(action['actor_key_id'])
        if not entry: raise Rejected(f"unknown key id {action['actor_key_id']}")
        workflow.check_role(entry['role'], action['event_type'])
        if not crypto.verify(action, signature, self.home / entry['public_key']): raise Rejected('invalid signature')

    # ---------- reading ----------
    def records(self, batch_id=None):
        q, args = ('SELECT record FROM events ORDER BY seq', ()) if batch_id is None else \
                  ('SELECT record FROM events WHERE batch_id=? ORDER BY seq', (batch_id,))
        return [json.loads(r[0]) for r in self.con.execute(q, args)]

    def view(self, batch_id): return workflow.replay(r['action'] for r in self.records(batch_id))
    def count(self): return self.con.execute('SELECT COUNT(*) FROM events').fetchone()[0]
    def head(self): return self.con.execute('SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()[0]
    def merkle_root(self): return merkle.root([r['event_hash'] for r in self.records()])

    def certificate(self, cert_id, document=None):
        """Certificate check: ledger integrity, signature, revocation and optional document hash."""
        row = self.con.execute("SELECT batch_id FROM events WHERE cert_id=? ORDER BY seq LIMIT 1", (cert_id,)).fetchone()
        if not row: return {'cert_id': cert_id, 'valid': False, 'reason': 'NOT FOUND'}
        ok, msg = self.audit()
        if not ok: return {'cert_id': cert_id, 'valid': False, 'reason': 'LEDGER INVALID: ' + msg}
        view = self.view(row[0])
        issued = next(r for r in self.records(row[0]) if r['action']['event_type'] == 'QC_APPROVED')
        out = {'cert_id': cert_id, 'batch_id': row[0], 'batch_state': view['state'], 'signer': issued['action']['actor_key_id']}
        if view['cert_status'] != 'VALID': return dict(out, valid=False, reason='CERTIFICATE REVOKED')
        if document and crypto.hash_file(document) != issued['action']['document_hash']:
            return dict(out, valid=False, reason='WARNING: document was modified, hash does not match')
        return dict(out, valid=True, reason='signature, ledger' + (' and document' if document else '') + ' OK')

    # ---------- audit ----------
    def audit(self, signatures=True, expected_head=None):
        return audit_records(self.records(), self.policy, self.home if signatures else None, expected_head)

def audit_records(records, policy, key_home=None, expected_head=None):
    """Recompute hashes and links, verify signatures and roles, replay the workflow.
    expected_head is a head hash stored somewhere the attacker cannot reach (external trust anchor)."""
    prev, views, nonces = ZERO, {}, set()
    if not records: return False, 'ledger is empty'
    for i, r in enumerate(records):
        body = {k: v for k, v in r.items() if k != 'event_hash'}
        if crypto.hash_obj(body) != r['event_hash']: return False, f'event {i}: content changed (digest mismatch)'
        if r['seq'] != i or r['prev_hash'] != prev: return False, f'event {i}: broken link to previous event'
        prev = r['event_hash']; a = r['action']
        if i == 0:
            if a.get('policy_hash') != crypto.hash_obj(policy): return False, 'actor policy differs from genesis'
            continue
        if a['nonce'] in nonces: return False, f'event {i}: repeated nonce'
        nonces.add(a['nonce'])
        try:
            entry = policy.get(a['actor_key_id'])
            if not entry: raise Rejected('unknown key id')
            workflow.check_role(entry['role'], a['event_type'])
            views[a['batch_id']] = workflow.step(views.get(a['batch_id'], workflow.empty()), a)
        except Rejected as e: return False, f'event {i}: {e}'
        if key_home:
            pub = Path(key_home) / entry['public_key']
            if crypto.hash_file(pub) != entry['key_sha256']: return False, f"public key of {a['actor_key_id']} was replaced"
            if not crypto.verify(a, r['signature'], pub): return False, f'event {i}: signature invalid'
    if expected_head and prev != expected_head: return False, 'head hash differs from the external anchor (history was cut or rewritten)'
    return True, f'{len(records)} events verified'
