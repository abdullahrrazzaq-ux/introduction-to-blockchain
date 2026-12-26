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
