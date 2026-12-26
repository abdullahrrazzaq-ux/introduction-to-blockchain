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
