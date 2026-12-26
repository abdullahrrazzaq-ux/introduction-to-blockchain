"""Toy PoW and PoS models (weeks 5 and 6). They are teaching models and do not secure this ledger."""
import collections, random, time
from .crypto import hash_obj

def mine(header, difficulty):
    nonce, start = 0, time.perf_counter()
    while True:
        h = hash_obj(dict(header, nonce=nonce))
        if h.startswith('0' * difficulty): return nonce, h, nonce + 1, time.perf_counter() - start
        nonce += 1

def pow_table(head, trials=8, levels=(1, 2, 3, 4)):
    rows = []
    for d in levels:
        runs = [mine({'prev': head, 'trial': t}, d) for t in range(trials)]
        rows.append({'model': 'PoW', 'setting': f'difficulty {d}', 'expected': 16 ** d,
                     'measured': round(sum(r[2] for r in runs) / trials, 1), 'unit': 'mean attempts',
                     'mean_seconds': round(sum(r[3] for r in runs) / trials, 6)})
    return rows

def pos_table(rounds=10000, seed=2026, slash=False):
    stake = {'MFG': 50, 'QC': 30, 'LOG': 20}
    if slash: stake['MFG'] -= 20
    start = time.perf_counter()
    picks = collections.Counter(random.Random(seed).choices(list(stake), weights=list(stake.values()), k=rounds))
    per = (time.perf_counter() - start) / rounds; total = sum(stake.values())
    return [{'model': 'PoS' + (' (MFG slashed)' if slash else ''), 'setting': f'{n} stake {s}', 'expected': round(100 * s / total, 1),
             'measured': round(100 * picks[n] / rounds, 1), 'unit': '% of slots', 'mean_seconds': round(per, 9)} for n, s in stake.items()]
