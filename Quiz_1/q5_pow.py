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
