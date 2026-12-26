"""Command line interface."""
import argparse, csv, json, shutil, sqlite3, sys, tempfile
from pathlib import Path
from . import bench, consensus, crypto, merkle, peers
from .ledger import Ledger, audit_records
from .workflow import Rejected

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / 'data' / 'sample_events.json'

def show(rec):
    a = rec['action']; print(f"APPENDED {rec['event_id']} {a['event_type']:13} {a['batch_id']} by {a['actor_key_id']} hash={rec['event_hash'][:16]}")

def attempt(title, fn):
    """Run something that must be refused, and print the reason."""
    try: fn()
    except Rejected as e: print(f'REJECTED ({title}): {e}'); return True
    print(f'ERROR ({title}): was accepted'); return False

def trace(led, batch):
    rows = led.records(batch)
    if not rows: raise Rejected(f'batch {batch} not found')
    for r in rows:
        a = r['action']; extra = ' '.join(x for x in (a['cert_id'], a['note']) if x)
        print(f"  {r['event_id']} {a['timestamp_utc']} {a['event_type']:13} {a['actor_key_id']:9} {extra}")
    v = led.view(batch); print(f"CURRENT STATE: {v['state']} | certificate: {v['cert_id'] or '-'} {v['cert_status'] or ''}")

def load_sample(led):
    for e in json.loads(SAMPLE.read_text())['events']:
        doc = None
        if e.get('report'):
            path = led.home / 'offchain' / f"{e['cert_id']}.txt"; path.write_text(e['report'], encoding='utf-8'); doc = crypto.hash_file(path)
        led.submit(e['actor'], e['event_type'], e['batch_id'], cert_id=e.get('cert_id'), document_hash=doc,
                   note=e.get('note', ''), nonce=e['nonce'], timestamp=e['timestamp_utc'])

def tampered_copy(led, change):
    """Work on a copied database, never on the real one."""
    tmp = Path(tempfile.mkdtemp(prefix='ft_tamper_')); shutil.copy(led.db, tmp / 'copy.sqlite')
    con = sqlite3.connect(tmp / 'copy.sqlite')
    con.execute('DROP TRIGGER no_update'); con.execute('DROP TRIGGER no_delete'); change(con); con.commit()
    rows = [json.loads(r[0]) for r in con.execute('SELECT record FROM events ORDER BY seq')]; con.close(); shutil.rmtree(tmp)
    return rows

def demo(home):
    """The 8-step demonstration script from the project brief."""
    if Path(home).exists(): shutil.rmtree(home)
    ok = []
    print('== 1. Fresh setup =='); led = Ledger.init(home); load_sample(led)
    rows = led.records()[1:]; lots = {r['action']['batch_id'] for r in rows}
    certs = [r for r in rows if r['action']['event_type'] == 'QC_APPROVED']
    print(f'{len(lots)} synthetic batches, {len(certs)} signed QC certificates, {len(rows)} events loaded'); ok.append(len(lots) >= 10 and len(certs) >= 5)
    print('\n== 2. Create two new batches ==')
    for b in ('LOT-DEMO-1', 'LOT-DEMO-2'): show(led.submit('MFG-A-01', 'BATCH_CREATED', b, note='demo batch'))
    print('\n== 3. Approve one with a signed QC event ==')
    report = led.home / 'offchain' / 'CERT-DEMO-1.txt'; report.write_text('Synthetic report: LOT-DEMO-1 passed\n')
    act = led.make_action('QC-A-01', 'QC_APPROVED', 'LOT-DEMO-1', cert_id='CERT-DEMO-1', document_hash=crypto.hash_file(report)); sig = led.sign(act)
    show(led.append(act, sig)); before = led.count()
    print('\n== 4. Requests that must be refused ==')
    ok.append(attempt('logistics tries to approve', lambda: led.submit('LOG-A-01', 'QC_APPROVED', 'LOT-DEMO-2', cert_id='X', document_hash='0'*64)))
    ok.append(attempt('dispatch before approval', lambda: led.submit('LOG-A-01', 'DISPATCHED', 'LOT-DEMO-2')))
    ok.append(attempt('replay of accepted approval', lambda: led.append(act, sig)))
    changed = led.make_action('QC-A-01', 'QC_APPROVED', 'LOT-DEMO-2', cert_id='CERT-X', document_hash='0'*64); s2 = led.sign(changed)
    ok.append(attempt('payload changed after signing', lambda: led.append(dict(changed, cert_id='CERT-Y'), s2)))
    ok.append(attempt('signed with the wrong key', lambda: led.append(changed, led.sign(changed, 'LOG-A-01'))))
    print('events before and after refusals:', before, led.count()); ok.append(before == led.count())
    print('\n== 5. Dispatch, receive, trace, verify ==')
    show(led.submit('LOG-A-01', 'DISPATCHED', 'LOT-DEMO-1')); show(led.submit('LOG-A-01', 'RECEIVED', 'LOT-DEMO-1')); trace(led, 'LOT-DEMO-1')
    c = led.certificate('CERT-DEMO-1', report); print(c); ok.append(c['valid'])
    report.write_text('Synthetic report: LOT-DEMO-1 passed with distinction\n')
    c = led.certificate('CERT-DEMO-1', report); print(c); ok.append(not c['valid'])
    print('\n== 6. Revoke certificate, then recall =='); show(led.submit('QC-A-01', 'CERT_REVOKED', 'LOT-DEMO-1', cert_id='CERT-DEMO-1', note='sensor calibration error'))
    c = led.certificate('CERT-DEMO-1'); print(c); ok.append(not c['valid'])
    show(led.submit('MFG-A-01', 'RECALLED', 'LOT-DEMO-1', note='precautionary recall')); trace(led, 'LOT-DEMO-1')
    print('\n== 7. Tampering with a copied history ==')
    print('real ledger          :', led.audit())
    def edit(con):
        r = json.loads(con.execute('SELECT record FROM events WHERE seq=1').fetchone()[0]); r['action']['batch_id'] = 'LOT-FAKE'
        con.execute('UPDATE events SET record=? WHERE seq=1', (json.dumps(r),))
    a1 = audit_records(tampered_copy(led, edit), led.policy, led.home); print('one event edited     :', a1)
    def cut(con): con.execute('DELETE FROM events WHERE seq > (SELECT MAX(seq)-2 FROM events)')
    short = tampered_copy(led, cut); a2 = audit_records(short, led.policy, led.home); a3 = audit_records(short, led.policy, led.home, led.head())
    print('last 2 events cut    :', a2, '<- a hash chain alone does NOT notice this'); print('same, with head anchor:', a3)
    ok += [led.audit()[0], not a1[0], a2[0], not a3[0]]
    print('\n== 8. Merkle proof and three peers ==')
    leaves = [r['event_hash'] for r in led.records()]; rt = merkle.root(leaves); p = merkle.proof(leaves, 5)
    print('Merkle root', rt); print(f'proof for event 5 uses {len(p)} hashes instead of {len(leaves)}:', merkle.check(leaves[5], p, rt)); ok.append(merkle.check(leaves[5], p, rt))
    ok.append(peers.demo(led)); led.close()
    print(f'\nDEMO CHECKS PASSED: {sum(ok)} / {len(ok)}'); return 0 if all(ok) else 1

def parser():
    p = argparse.ArgumentParser(prog='factorytrace', description='Educational offline traceability ledger')
    p.add_argument('--home', default=str(ROOT / 'runtime'), help='folder for ledger, keys and private documents')
    s = p.add_subparsers(dest='cmd', required=True)
    s.add_parser('init', help='create keys, policy and genesis event')
    s.add_parser('load-sample', help='append the synthetic batches in data/sample_events.json')
    for name, actor in (('register', 'MFG-A-01'), ('approve', 'QC-A-01'), ('reject', 'QC-A-01'), ('dispatch', 'LOG-A-01'), ('receive', 'LOG-A-01'), ('recall', 'MFG-A-01'), ('revoke', 'QC-A-01')):
        c = s.add_parser(name); c.add_argument('batch'); c.add_argument('--actor', default=actor); c.add_argument('--note', default='')
        if name in ('approve', 'revoke'): c.add_argument('--cert', required=True)
        if name == 'approve': c.add_argument('--document', required=True, help='private QC report, only its hash is stored')
    c = s.add_parser('trace'); c.add_argument('batch')
    c = s.add_parser('verify'); c.add_argument('cert'); c.add_argument('--document')
    c = s.add_parser('audit'); c.add_argument('--expected-head')
    s.add_parser('anchor', help='print the head hash and Merkle root to store outside this computer')
    s.add_parser('peers')
    c = s.add_parser('consensus'); c.add_argument('--out', default=str(ROOT / 'evidence'))
    c = s.add_parser('benchmark'); c.add_argument('--out', default=str(ROOT / 'evidence'))
    s.add_parser('demo', help='full demonstration in a fresh folder (deletes only <home>/demo)')
    return p

EVENTS = {'register': 'BATCH_CREATED', 'approve': 'QC_APPROVED', 'reject': 'QC_REJECTED', 'dispatch': 'DISPATCHED', 'receive': 'RECEIVED', 'recall': 'RECALLED', 'revoke': 'CERT_REVOKED'}

def main(argv=None):
    a = parser().parse_args(argv)
    try: return run(a)
    except (Rejected, RuntimeError, OSError) as e:
        print('ERROR:', e, file=sys.stderr); return 2

def run(a):
    if a.cmd == 'demo': return demo(Path(a.home) / 'demo')
    if a.cmd == 'benchmark': bench.run(a.out); return 0
    if a.cmd == 'consensus':
        rows = consensus.pow_table('demo-head') + consensus.pos_table() + consensus.pos_table(slash=True)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        with open(Path(a.out) / 'consensus.csv', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
        for r in rows: print(f"{r['model']:19} {r['setting']:14} expected={r['expected']:>8} measured={r['measured']:>9} {r['unit']:14} time={r['mean_seconds']:.7f}s")
        print('Toy models only. No network, no real stake, no finality.'); return 0
    if a.cmd == 'init': Ledger.init(a.home).close(); print('Created ledger, 4 demo identities and policy in', a.home); return 0
    led = Ledger(a.home)
    try:
        if a.cmd == 'load-sample': load_sample(led); print('events in ledger:', led.count())
        elif a.cmd in EVENTS:
            doc = None
            if a.cmd == 'approve':
                doc = crypto.hash_file(a.document); shutil.copy(a.document, led.home / 'offchain' / f'{a.cert}.txt') if Path(a.document).resolve() != (led.home / 'offchain' / f'{a.cert}.txt').resolve() else None
            show(led.submit(a.actor, EVENTS[a.cmd], a.batch, cert_id=getattr(a, 'cert', None), document_hash=doc, note=a.note))
        elif a.cmd == 'trace': trace(led, a.batch)
        elif a.cmd == 'verify':
            r = led.certificate(a.cert, a.document); print(json.dumps(r, indent=2)); return 0 if r['valid'] else 1
        elif a.cmd == 'audit':
            ok, msg = led.audit(expected_head=a.expected_head); print('AUDIT', 'OK:' if ok else 'FAILED:', msg); return 0 if ok else 1
        elif a.cmd == 'anchor': print('events', led.count()); print('head  ', led.head()); print('merkle', led.merkle_root())
        elif a.cmd == 'peers': return 0 if peers.demo(led) else 1
        return 0
    finally: led.close()
