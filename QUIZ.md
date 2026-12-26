# Quiz 1: Lab-Based PBL Quiz

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Course: Introduction to Blockchain. Coverage: Labs 01 to 05. Total: 50 marks.

| Question | Topic | Marks |
|---|---|---|
| [Q1](#q1) | Conflicting certificate registries | 10 |
| [Q2](#q2) | Transaction admission under conflicting order | 10 |
| [Q3](#q3) | Byte-level integrity dispute | 10 |
| [Q4](#q4) | Inconsistent peer observations | 10 |
| [Q5](#q5) | Competing Proof-of-Work claims | 10 |

Executed notebook: [Quiz_1_Colab.ipynb](Quiz_1/Quiz_1_Colab.ipynb). Full terminal output: [terminal_output.txt](Quiz_1/terminal_output.txt). Generated files: [artifacts](Quiz_1/artifacts).

---

<a id="q1"></a>

## Q1. Conflicting certificate registries (10 marks)

**Task:** Store the registrar and employer snapshots in SQLite, export both to CSV, classify every disagreement and decide the real status of C-101, C-102, C-103 and C-109.

### Answer

| Seq | Classification |
|---|---|
| 1 | match |
| 2 | event changed (C-102 to C-109) and authority changed (Registrar to Employer) |
| 3 | match |
| 4 | missing in employer copy |
| 5 | missing in registrar copy |

**Authoritative status:** C-101 is revoked. C-102 is valid. C-103 is valid. C-109 was never issued.

Only the registrar may issue or revoke. So the employer rows 2 and 5 have no effect: C-109 is not a real certificate and C-102 is not revoked. The missing row 4 in the employer copy does not cancel C-103.

**Consensus?** No. The copies differ at sequence 2, 4 and 5, and there was no process in which both sides checked and agreed on events. We can decide the status only because the policy names one authority. Even two equal copies would show replication, not consensus.

### Output

![Q1 output](Quiz_1/screenshots/q1_output.png)

### Code

<details>
<summary>Show q1_registry_conflict.py</summary>

```python
#!/usr/bin/env python3
"""Q1: two SQLite ledger snapshots, CSV export, discrepancy report, authoritative status."""
import csv, sqlite3
from pathlib import Path

AUTHORITY = 'Registrar'
REGISTRAR = [(1, 'Issue C-101', 'Registrar'), (2, 'Issue C-102', 'Registrar'),
             (3, 'Revoke C-101', 'Registrar'), (4, 'Issue C-103', 'Registrar')]
EMPLOYER = [(1, 'Issue C-101', 'Registrar'), (2, 'Issue C-109', 'Employer'),
            (3, 'Revoke C-101', 'Registrar'), (5, 'Revoke C-102', 'Employer')]

def build(name, rows):
    """Create a persistent database, then read it back and export exactly what was stored."""
    db = Path(f'{name}.sqlite'); db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, event TEXT NOT NULL, authority TEXT NOT NULL)')
    con.executemany('INSERT INTO events VALUES(?,?,?)', rows)
    con.commit(); con.close()
    con = sqlite3.connect(db)      # reopen: proves the data is on disk
    stored = con.execute('SELECT seq,event,authority FROM events ORDER BY seq').fetchall()
    con.close()
    with open(f'{name}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['seq', 'event', 'authority']); w.writerows(stored)
    return {s: (e, a) for s, e, a in stored}

def compare(reg, emp):
    report = []
    for seq in sorted(reg.keys() | emp.keys()):
        r, e = reg.get(seq), emp.get(seq)
        if r is None: kinds = ['MISSING_IN_REGISTRAR']
        elif e is None: kinds = ['MISSING_IN_EMPLOYER']
        else:
            kinds = (['EVENT_CHANGED'] if r[0] != e[0] else []) + (['AUTHORITY_CHANGED'] if r[1] != e[1] else [])
        report.append({'seq': seq, 'classification': ' + '.join(kinds) or 'MATCH',
                       'registrar': ' / '.join(r) if r else '(missing)',
                       'employer': ' / '.join(e) if e else '(missing)'})
    return report

def status(ledger, cert):
    """Replay only events approved by the authorized issuer."""
    result = 'NEVER ISSUED'
    for seq in sorted(ledger):
        event, who = ledger[seq]
        action, cid = event.split()
        if who == AUTHORITY and cid == cert:
            result = 'VALID (issued)' if action == 'Issue' else 'REVOKED'
    return result

reg, emp = build('registrar', REGISTRAR), build('employer', EMPLOYER)
for name in ('registrar', 'employer'):
    print(f'--- {name}.csv ---'); print(Path(f'{name}.csv').read_text().strip())
report = compare(reg, emp)
with open('discrepancy_report.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=report[0]); w.writeheader(); w.writerows(report)
print('\n--- DISCREPANCY REPORT ---')
for r in report: print(f"seq {r['seq']}: {r['classification']:35} registrar={r['registrar']:26} employer={r['employer']}")
print('\n--- AUTHORITATIVE STATUS (registrar ledger) ---')
final = {c: status(reg, c) for c in ('C-101', 'C-102', 'C-103', 'C-109')}
for c, s in final.items(): print(c, '->', s)
print('Copies identical?', reg == emp)
assert [r['classification'] for r in report] == ['MATCH', 'EVENT_CHANGED + AUTHORITY_CHANGED', 'MATCH', 'MISSING_IN_EMPLOYER', 'MISSING_IN_REGISTRAR']
assert final == {'C-101': 'REVOKED', 'C-102': 'VALID (issued)', 'C-103': 'VALID (issued)', 'C-109': 'NEVER ISSUED'}
print('PASS: Q1')
```

</details>

---

<a id="q2"></a>

## Q2. Transaction admission under conflicting order (10 marks)

**Task:** Process seven transactions from A = 80, B = 20, C = 0, repeat with T1 and T2 exchanged, build linked blocks, then test editing and full re-hashing.

### Answer

| Order | Accepted | Final A | Final B | Final C |
|---|---|---|---|---|
| Original | T1, T2, T4, T7 | 25 | 10 | 65 |
| T2 before T1 | T1 only | 30 | 70 | 0 |

**Why the results differ:** B starts with 20. If T2 comes first, B cannot pay 60. C then receives nothing, so T4 also fails. In the original order T4 gives A more money, so T7 works. In the exchanged order A has only 30, so T7 fails.

T3 is rejected, so it does not use up nonce 2. That is why T7 may use nonce 2 in the original order. T5 fails because A already used nonce 1.

**(b)** Block 1 holds T1, T2 and T4. Block 2 holds T7. The original chain is valid. Changing the amount in block 1 is detected.

**(c)** After all hashes are computed again, the integrity validator says **True** for the forged chain. But T1 now moves 500 while A has only 80, and replaying the rules finds this. So the validator proves only that hashes and links fit together. It does not prove permission, because there are no signatures, and it does not prove correct balances. The changed tip hash helps only if someone kept the original tip hash.

### Output

![Q2 output](Quiz_1/screenshots/q2_output.png)

### Code

<details>
<summary>Show q2_transactions.py</summary>

```python
#!/usr/bin/env python3
"""Q2: transaction admission, linked blocks, tamper test, and a full re-hash attack."""
import copy, hashlib, json

START = {'A': 80, 'B': 20, 'C': 0}
T = {'T1': ('A', 'B', 50, 1), 'T2': ('B', 'C', 60, 1), 'T3': ('A', 'C', 40, 2), 'T4': ('C', 'A', 35, 1),
     'T5': ('A', 'B', 10, 1), 'T6': ('B', 'C', -5, 2), 'T7': ('A', 'C', 40, 2)}

def check(tx, bal, used):
    s, r, amt, nonce = tx['from'], tx['to'], tx['amount'], tx['nonce']
    if s not in bal or r not in bal: return 'unknown account'
    if s == r: return 'sender equals receiver'
    if type(amt) is not int or amt <= 0: return 'amount is not a positive integer'
    if (s, nonce) in used: return f'nonce {nonce} already used by {s}'
    if bal[s] < amt: return f'insufficient funds ({s} has {bal[s]}, needs {amt})'
    return None

def process(order, show=True):
    bal, used, accepted = dict(START), set(), []
    for tid in order:
        s, r, amt, nonce = T[tid]
        tx = {'id': tid, 'from': s, 'to': r, 'amount': amt, 'nonce': nonce}
        why = check(tx, bal, used)
        if why is None:
            bal[s] -= amt; bal[r] += amt; used.add((s, nonce)); accepted.append(tx)
        if show: print(f"{tid} {s}->{r} {amt:>3} nonce={nonce}  {'REJECT' if why else 'ACCEPT'}  {why or 'all rules satisfied':40} A={bal['A']} B={bal['B']} C={bal['C']}")
    return bal, accepted

def digest(obj): return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
def body(b): return {k: v for k, v in b.items() if k != 'hash'}
def block(height, prev, txs):
    b = {'height': height, 'previous_hash': prev, 'transactions': txs}; b['hash'] = digest(b); return b
def validate(chain):
    """Integrity only: content hashes and links. It knows nothing about balances or permission."""
    for i, b in enumerate(chain):
        if digest(body(b)) != b['hash']: return False, f'block {i} content changed'
        if i and b['previous_hash'] != chain[i-1]['hash']: return False, f'block {i} link broken'
    return True, 'all hashes and links correct'
def replay(chain):
    """Rules check: re-run every transaction from the starting balances."""
    bal, used = dict(START), set()
    for b in chain[1:]:
        for tx in b['transactions']:
            why = check(tx, bal, used)
            if why: return False, f"{tx['id']}: {why}"
            bal[tx['from']] -= tx['amount']; bal[tx['to']] += tx['amount']; used.add((tx['from'], tx['nonce']))
    return True, bal

print('--- (a) ORIGINAL ORDER, start', START, '---')
f1, acc = process(['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'])
print('--- (a) T2 AND T1 EXCHANGED ---')
f2, acc2 = process(['T2', 'T1', 'T3', 'T4', 'T5', 'T6', 'T7'])
print('FINAL original :', f1, 'accepted', [t['id'] for t in acc])
print('FINAL exchanged:', f2, 'accepted', [t['id'] for t in acc2], '| same state?', f1 == f2)

first = [t for t in acc if t['id'] in ('T1', 'T2', 'T3', 'T4')]
second = [t for t in acc if t['id'] in ('T5', 'T6', 'T7')]
chain = [block(0, '0'*64, [{'genesis': START}])]
chain.append(block(1, chain[0]['hash'], first)); chain.append(block(2, chain[1]['hash'], second))
json.dump(chain, open('q2_chain.json', 'w'), indent=2)
print('\n--- (b) CHAIN ---')
for b in chain: print(b['height'], b['hash'], 'txs:', [t.get('id', 'genesis') for t in b['transactions']])
print('original chain  :', validate(chain))
edited = copy.deepcopy(chain); edited[1]['transactions'][0]['amount'] = 500
print('edited copy     :', validate(edited))

print('\n--- (c) EDIT + RECOMPUTE ALL HASHES ---')
forged = copy.deepcopy(edited)
for i in range(1, len(forged)):
    forged[i]['previous_hash'] = forged[i-1]['hash']; forged[i]['hash'] = digest(body(forged[i]))
json.dump(forged, open('q2_forged_chain.json', 'w'), indent=2)
print('integrity validator on forged chain:', validate(forged))
print('replaying the rules on forged chain:', replay(forged))
print('replaying the rules on original    :', replay(chain))
print('tip hash original:', chain[-1]['hash'][:16], '| tip hash forged:', forged[-1]['hash'][:16])
assert f1 == {'A': 25, 'B': 10, 'C': 65} and f2 == {'A': 30, 'B': 70, 'C': 0}
assert validate(chain)[0] and not validate(edited)[0] and validate(forged)[0] and not replay(forged)[0]
print('PASS: Q2')
```

</details>

---

<a id="q3"></a>

## Q3. Byte-level integrity dispute (10 marks)

**Task:** Hash two exports that look the same, build a four-leaf Merkle tree, change the order and one event, and judge the claim that a matching root proves authorization.

### Answer

**(a)** Export A has 11 bytes and export B has 12 bytes. The extra byte is `0a`, the LF newline, which most editors do not show. Python and `sha256sum` agree on both files. The two digests differ in **139 of 256 bits**. One changed byte changes about half of the bits, which is normal for SHA-256.

**(b)**

| Tree | Root (first 16 characters) | Nodes that changed |
|---|---|---|
| Original | `33c02ddc8a7bb7b6` | |
| Events 2 and 3 exchanged | `a93839220d8a92f4` | H1, H2, H01, H23, root |
| Event 4 replaced | `19cbb723e3d3c43c` | H3, H23, root |

The exchange keeps the same four leaf hashes but in other positions, so the root commits to order as well as content. Replacing event 4 changes only its path to the root, and H01 stays the same. All full digests are in the output.

**(c)** The claim is wrong. In the experiment, a stranger who only typed the four texts got exactly the same root, without any registrar key. A matching root proves the same content in the same order. To prove that the registrar approved it, the registrar must sign the root or the events, and we must trust the public key.

### Output

![Q3 output](Quiz_1/screenshots/q3_output.png)

### Code

<details>
<summary>Show q3_merkle.py</summary>

```python
#!/usr/bin/env python3
"""Q3: byte-level difference between exports and four-leaf Merkle trees (Lab 03 conventions)."""
import hashlib, subprocess
from pathlib import Path
H = lambda b: hashlib.sha256(b).hexdigest()

print('--- (a) EXPORTS ---')
Path('export_a.txt').write_bytes('issue C-202'.encode())
Path('export_b.txt').write_bytes('issue C-202\n'.encode())
d = {}
for n in ('export_a.txt', 'export_b.txt'):
    raw = Path(n).read_bytes(); d[n] = H(raw)
    linux = subprocess.run(['sha256sum', n], capture_output=True, text=True, check=True).stdout.split()[0]
    print(f'{n}: {len(raw)} bytes, hex tail {raw[-3:].hex(" ")}\n  python    {d[n]}\n  sha256sum {linux}  agree={linux == d[n]}')
    assert linux == d[n]
print('differing digest bits:', (int(d['export_a.txt'], 16) ^ int(d['export_b.txt'], 16)).bit_count(), 'of 256')

def tree(events, title):
    """Leaf = SHA256(utf-8 text); parent = SHA256(left raw 32 bytes + right raw 32 bytes)."""
    L = [H(e.encode()) for e in events]
    join = lambda a, b: H(bytes.fromhex(a) + bytes.fromhex(b))
    h01, h23 = join(L[0], L[1]), join(L[2], L[3]); root = join(h01, h23)
    print(f'\n{title}')
    for i, (e, x) in enumerate(zip(events, L)): print(f'  H{i}  {x}  {e!r}')
    print('  H01', h01); print('  H23', h23); print('  ROOT', root)
    return {'H0': L[0], 'H1': L[1], 'H2': L[2], 'H3': L[3], 'H01': h01, 'H23': h23, 'ROOT': root}

print('\n--- (b) MERKLE TREES ---')
base = ['issue C-201', 'issue C-202', 'revoke C-201', 'issue C-203']
t1 = tree(base, 'ORIGINAL')
t2 = tree([base[0], base[2], base[1], base[3]], 'EVENTS 2 AND 3 EXCHANGED')
t3 = tree(base[:3] + ['issue C-209'], 'EVENT 4 REPLACED')
changed = lambda t: [k for k in t1 if t1[k] != t[k]]
print('\nnodes changed after exchange   :', changed(t2))
print('nodes changed after replacement:', changed(t3))

print('\n--- (c) CAN SOMEONE WITHOUT ANY REGISTRAR KEY PRODUCE THE SAME ROOT? ---')
typed_by_stranger = ['issue C-201', 'issue C-202', 'revoke C-201', 'issue C-203']
again = tree(typed_by_stranger, 'BUILT BY A STRANGER WHO ONLY TYPED THE TEXT')
print('stranger root equals original root:', again['ROOT'] == t1['ROOT'], '(no key or identity was used)')
assert len({t1['ROOT'], t2['ROOT'], t3['ROOT']}) == 3 and again == t1
assert changed(t3) == ['H3', 'H23', 'ROOT']
print('PASS: Q3')
```

</details>

---

<a id="q4"></a>

## Q4. Inconsistent peer observations (10 marks)

**Task:** Run four UDP peers in a ring, inject six messages, repeat with the P2 to P3 link disabled, and judge whether equal histories prove consensus.

### Answer

**(a) Full ring**

| Peer | Accepted | Duplicate | Rejected | Forwarded |
|---|---|---|---|---|
| P0 | 3 | 1 | 1 (M5) | 3 |
| P1 | 3 | 0 | 1 (M3) | 3 |
| P2 | 3 | 2 | 0 | 3 |
| P3 | 3 | 1 | 0 | 3 |

All peers end with ISSUE C-301, REVOKE C-301 and ISSUE C-399.

**(b) P2 to P3 disabled**

| Peer | Receipt history | Missing |
|---|---|---|
| P0 | ISSUE C-301, REVOKE C-301 | ISSUE C-399 |
| P1 | ISSUE C-301, REVOKE C-301 | ISSUE C-399 |
| P2 | all three | nothing |
| P3 | REVOKE C-301 | ISSUE C-301, ISSUE C-399 |

P3 knows that C-301 was revoked but never saw it issued. M4 still reaches everyone because it starts at P3 and does not need the broken link. The run ends: each peer forwards a message only once, the program waits until the network is silent, and the output shows 0 peer threads alive.

**(c)** No. M3 was rejected only because its ID did not fit the text. M6 had the same text, ISSUE C-399, with a freshly computed ID, and every peer in the full ring accepted it. Nobody checked who sent it. So a matching ID shows that the text is complete, not that it was authorized. Equal histories show that messages arrived, not that peers voted or agreed. Signatures and a consensus rule are missing.

### Output

![Q4 output](Quiz_1/screenshots/q4_output.png)

### Code

<details>
<summary>Show q4_udp_peers.py</summary>

```python
#!/usr/bin/env python3
"""Q4: four real UDP peers in a ring P0->P1->P2->P3->P0 on 127.0.0.1."""
import csv, hashlib, json, socket, threading, time
N = 4
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
def packet(payload, mid=None): return json.dumps({'payload': payload, 'id': mid or sha(payload)}).encode()
M1 = packet('ISSUE C-301')
INJECTIONS = [('M1', 0, M1), ('M2', 2, M1), ('M3', 1, packet('ISSUE C-399', sha('ISSUE C-301'))),
              ('M4', 3, packet('REVOKE C-301')), ('M5', 0, b'{this is not json'), ('M6', 2, packet('ISSUE C-399'))]

def run(name, blocked=()):
    print(f'\n===== RUN: {name} =====')
    socks = []
    for _ in range(N):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(('127.0.0.1', 0)); s.settimeout(.05); socks.append(s)
    addr = [s.getsockname() for s in socks]
    seen = [set() for _ in range(N)]; log = []; lock = threading.Lock(); stop = threading.Event()
    state = {'injection': '', 'last': time.monotonic()}

    def record(peer, result, detail, fwd='-'):
        with lock:
            state['last'] = time.monotonic()
            log.append({'injection': state['injection'], 'peer': f'P{peer}', 'result': result, 'detail': detail, 'forwarded': fwd})
            print(f"  {state['injection']} P{peer} {result:9} {detail:46} forward={fwd}")

    def peer(i):
        while not stop.is_set():
            try: data, _ = socks[i].recvfrom(4096)
            except socket.timeout: continue
            except OSError: return
            try:
                m = json.loads(data.decode()); payload, mid = m['payload'], m['id']
                if not isinstance(payload, str): raise ValueError
            except (ValueError, KeyError, TypeError):
                record(i, 'REJECTED', 'malformed datagram (invalid JSON)'); continue
            if sha(payload) != mid:
                record(i, 'REJECTED', f'{payload}: id does not match payload'); continue
            if mid in seen[i]:
                record(i, 'DUPLICATE', payload); continue
            seen[i].add(mid); nxt = (i + 1) % N
            if (i, nxt) in blocked: record(i, 'ACCEPTED', payload, f'BLOCKED P{i}->P{nxt}')
            else:
                record(i, 'ACCEPTED', payload, f'P{i}->P{nxt}'); socks[i].sendto(data, addr[nxt])

    threads = [threading.Thread(target=peer, args=(i,), daemon=True) for i in range(N)]
    for t in threads: t.start()
    outside = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); began = time.monotonic()
    for mid, target, data in INJECTIONS:
        before = len(log); state['injection'] = mid; state['last'] = time.monotonic()
        outside.sendto(data, addr[target]); deadline = time.monotonic() + 5
        # wait until the message was handled and the network has been silent for 0.3 s
        while time.monotonic() < deadline and (len(log) == before or time.monotonic() - state['last'] < .3): time.sleep(.02)
    stop.set()
    for t in threads: t.join(timeout=2)
    for s in socks + [outside]: s.close()
    alive = sum(t.is_alive() for t in threads)
    print(f'TERMINATED: elapsed={time.monotonic()-began:.2f}s, peer threads still alive={alive}, messages logged={len(log)}')
    assert alive == 0
    with open(f'q4_log_{name}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=log[0]); w.writeheader(); w.writerows(log)
    summary = {}
    print('SUMMARY  accepted duplicate rejected forwarded  receipt history')
    for i in range(N):
        mine = [r for r in log if r['peer'] == f'P{i}']; count = lambda k: sum(r['result'] == k for r in mine)
        hist = [r['detail'] for r in mine if r['result'] == 'ACCEPTED']; summary[f'P{i}'] = hist
        fwd = sum(r['forwarded'].startswith('P') for r in mine)
        print(f"  P{i}     {count('ACCEPTED'):^8} {count('DUPLICATE'):^9} {count('REJECTED'):^8} {fwd:^9}  {hist}")
    return summary

full = run('full_ring')
cut = run('link_P2_P3_disabled', blocked={(2, 3)})
print('\n===== DIFFERENCES =====')
for p in full: print(p, 'missing after link removal:', [x for x in full[p] if x not in cut[p]] or 'nothing')
assert all(sorted(h) == ['ISSUE C-301', 'ISSUE C-399', 'REVOKE C-301'] for h in full.values())
assert cut['P3'] == ['REVOKE C-301'] and cut['P0'] == cut['P1'] == ['ISSUE C-301', 'REVOKE C-301']
print('PASS: Q4')
```

</details>

---

<a id="q5"></a>

## Q5. Competing Proof-of-Work claims (10 marks)

**Task:** Mine three headers at difficulty 2, 3 and 4, reuse a winning nonce on changed headers, and judge two claims made by a miner.

### Answer

**(a)** Attempts (nonce + 1). Nonces, digests and times are in the output and in `q5_runs.csv`.

| Difficulty | C-410 | C-411 | C-412 | Mean | Theory |
|---|---|---|---|---|---|
| 2 | 257 | 988 | 201 | 482.0 | 256 |
| 3 | 4,142 | 12,089 | 6,182 | 7,471.0 | 4,096 |
| 4 | 219,095 | 37,119 | 11,805 | 89,339.7 | 65,536 |

The mean grows strongly with difficulty. Three runs per level are few, so the means are not close to theory.

**(b)** Winning nonce 4141 for C-410 at difficulty 3:

| Header | Meets target | Matches stored digest |
|---|---|---|
| original | yes | yes |
| data changed to C-499 | no | no |
| previous_hash changed to def456 | no | no |

**(c)** Both claims are wrong.
1. In my own nine runs, C-412 at difficulty 4 needed 11,805 attempts and C-411 at difficulty 3 needed 12,089. Higher difficulty means more attempts on average, not in every run.
2. I mined the forged block C-499 again and found nonce 182. Its digest starts with 000, so it meets the target, but it is not the original block. To show that a block is unchanged, we must also compare its digest with the trusted stored digest.

### Output

![Q5 output](Quiz_1/screenshots/q5_output.png)

### Code

<details>
<summary>Show q5_pow.py</summary>

```python
#!/usr/bin/env python3
"""Q5: toy Proof-of-Work using the Lab 05 header and serialization. No real mining."""
import csv, hashlib, json, time
def h(header, nonce): return hashlib.sha256(json.dumps(dict(header, nonce=nonce), sort_keys=True).encode()).hexdigest()
def mine(header, d):
    nonce, start = 0, time.perf_counter()
    while True:
        x = h(header, nonce)
        if x.startswith('0'*d): return {'nonce': nonce, 'attempts': nonce+1, 'seconds': round(time.perf_counter()-start, 4), 'digest': x}
        nonce += 1
head = lambda data, prev='abc123': {'height': 7, 'previous_hash': prev, 'data': data}

print('--- (a) NINE RUNS ---')
rows = []
for d in (2, 3, 4):
    for c in ('C-410', 'C-411', 'C-412'):
        r = {'difficulty': d, 'certificate': c, **mine(head(f'issue certificate {c}'), d)}; rows.append(r)
        print(f"d={d} {c} nonce={r['nonce']:>6} attempts={r['attempts']:>6} time={r['seconds']:.4f}s {r['digest']}")
with open('q5_runs.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
for d in (2, 3, 4):
    a = [r['attempts'] for r in rows if r['difficulty'] == d]
    print(f'difficulty {d}: mean attempts = {sum(a)/3:>9.1f}   theoretical average = {16**d}')

print('\n--- (b) REUSE THE C-410 DIFFICULTY-3 NONCE ---')
win = next(r for r in rows if r['difficulty'] == 3 and r['certificate'] == 'C-410')
for name, hd in [('original', head('issue certificate C-410')), ('data -> C-499', head('issue certificate C-499')),
                 ('previous_hash -> def456', head('issue certificate C-410', 'def456'))]:
    x = h(hd, win['nonce'])
    print(f"{name:24} {x} meets target={x.startswith('000')} matches stored={x == win['digest']}")

print('\n--- (c) TESTING THE CLAIMS ---')
d3 = [(r['certificate'], r['attempts']) for r in rows if r['difficulty'] == 3]
d4 = [(r['certificate'], r['attempts']) for r in rows if r['difficulty'] == 4]
print('smallest d=4 run in the nine:', min(d4, key=lambda t: t[1]), '| largest d=3 run in the nine:', max(d3, key=lambda t: t[1]))
extra = [f'C-{n}' for n in range(413, 433)]
e3 = {c: mine(head(f'issue certificate {c}'), 3)['attempts'] for c in extra}
e4 = {c: mine(head(f'issue certificate {c}'), 4)['attempts'] for c in extra}
lo, hi = min(e4, key=e4.get), max(e3, key=e3.get)
print(f'20 more headers: {lo} at d=4 took {e4[lo]} attempts, {hi} at d=3 took {e3[hi]} attempts -> d=4 cheaper here: {e4[lo] < e3[hi]}')
fake = mine(head('issue certificate C-499'), 3)
print(f"re-mined FORGED block C-499: nonce={fake['nonce']} digest={fake['digest']} meets target=True, matches stored={fake['digest'] == win['digest']}")
assert h(head('issue certificate C-410'), win['nonce']) == win['digest'] and fake['digest'] != win['digest']
print('PASS: Q5')
```

</details>

---

Claude (Anthropic) was used to help prepare the quiz code and explanations.
