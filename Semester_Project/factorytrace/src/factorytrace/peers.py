"""Three UDP replicas on 127.0.0.1 with acknowledgments and retries (week 4).
This is event propagation, NOT consensus: nothing here chooses between two valid histories."""
import json, socket, threading, time
from . import crypto

class Node:
    def __init__(self, index, policy, key_home):
        self.i, self.policy, self.home = index, policy, key_home
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(('127.0.0.1', 0)); self.sock.settimeout(.05)
        self.addr = self.sock.getsockname(); self.neighbours = []
        self.store, self.log, self.acks = {}, [], set()
        self.online, self.running = True, True
        self.busy = time.monotonic()
        self.thread = threading.Thread(target=self._loop, daemon=True); self.thread.start()

    def _note(self, result, text): self.log.append((result, text)); self.busy = time.monotonic()

    def _loop(self):
        while self.running:
            try: data, src = self.sock.recvfrom(65535)
            except socket.timeout: continue
            except OSError: return
            if not self.online: continue            # simulated outage: packet lost
            try:
                m = json.loads(data)
                if m['type'] == 'ack': self.acks.add((tuple(src), m['hash'])); continue
                self._event(m['record'], src)
            except (ValueError, KeyError, TypeError, AttributeError): self._note('REJECTED', 'malformed packet')

    def _event(self, r, src):
        seq, h = r['seq'], r['event_hash']
        if crypto.hash_obj({k: v for k, v in r.items() if k != 'event_hash'}) != h:
            return self._note('REJECTED', f'seq {seq}: digest mismatch')
        known = self.store.get(seq)
        if known is None and seq > 0:
            entry = self.policy.get(r['action']['actor_key_id'])
            if not entry or not crypto.verify(r['action'], r['signature'], self.home / entry['public_key']):
                return self._note('REJECTED', f'seq {seq}: signature invalid')
        self.sock.sendto(json.dumps({'type': 'ack', 'hash': h}).encode(), src)
        if known and known['event_hash'] == h: return self._note('DUPLICATE', f'seq {seq}')
        if known: return self._note('CONFLICT', f'seq {seq}: kept {known["event_hash"][:8]}, refused {h[:8]}')
        self.store[seq] = r; self._note('ACCEPTED', f'seq {seq} {r["action"]["event_type"]}')
        self.broadcast(r, skip=src)

    def send(self, record, addr): self.sock.sendto(json.dumps({'type': 'event', 'record': record}).encode(), addr)
    def broadcast(self, record, skip=None):
        for n in self.neighbours:
            if n.addr != skip: self.send(record, n.addr)

    def head(self): return self.store[max(self.store)]['event_hash'][:12] if self.store else '-'
    def close(self): self.running = False; self.thread.join(2); self.sock.close()

def make_network(policy, key_home, n=3):
    nodes = [Node(i, policy, key_home) for i in range(n)]
    for a in nodes: a.neighbours = [b for b in nodes if b is not a]
    return nodes

def settle(nodes, quiet=.25, limit=10):
    start = time.monotonic()
    time.sleep(.05)
    while time.monotonic() - start < limit and time.monotonic() - max(n.busy for n in nodes) < quiet: time.sleep(.02)

def deliver(client, record, node, tries=5, wait=.4):
    """Send one record from an outside client and wait for its ack. Returns the attempt number or None."""
    client.settimeout(.05)
    for attempt in range(1, tries + 1):
        client.sendto(json.dumps({'type': 'event', 'record': record}).encode(), node.addr)
        end = time.monotonic() + wait
        while time.monotonic() < end:
            try: m = json.loads(client.recvfrom(65535)[0])
            except socket.timeout: continue
            if m.get('hash') == record['event_hash']: return attempt
    return None

def table(nodes):
    for n in nodes:
        c = {k: sum(x[0] == k for x in n.log) for k in ('ACCEPTED', 'DUPLICATE', 'REJECTED', 'CONFLICT')}
        print(f"  node {n.i}: events={len(n.store):3} head={n.head():12} " + ' '.join(f'{k.lower()}={v}' for k, v in c.items()))

def demo(ledger):
    records = ledger.records(); nodes = make_network(ledger.policy, ledger.home)
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); client.bind(('127.0.0.1', 0))
    try:
        half = max(2, len(records) // 2)
        print(f'1) Normal sync of events 0..{half-1}, each sent to a different node')
        for r in records[:half]: deliver(client, r, nodes[r['seq'] % 3]); settle(nodes)
        table(nodes)
        print('2) Same event sent again'); deliver(client, records[1], nodes[0]); settle(nodes); print('  ', nodes[0].log[-1])
        print('3) Changed event, old digest')
        bad = json.loads(json.dumps(records[1])); bad['action']['batch_id'] = 'LOT-FAKE'
        deliver(client, bad, nodes[1], tries=1); print('  ', nodes[1].log[-1])
        print('4) Changed event, digest recomputed, signature cannot be recomputed')
        bad['seq'] = 900; bad['event_hash'] = crypto.hash_obj({k: v for k, v in bad.items() if k != 'event_hash'})
        deliver(client, bad, nodes[1], tries=1); print('  ', nodes[1].log[-1])
        print('5) Two different signed events compete for the same position')
        rival = json.loads(json.dumps(records[2])); rival['seq'] = 1
        rival['event_hash'] = crypto.hash_obj({k: v for k, v in rival.items() if k != 'event_hash'})
        deliver(client, rival, nodes[2], tries=1); print('  ', nodes[2].log[-1])
        print('   First received wins on each node. Real consensus would need a protocol to decide this.')
        print('6) Node 2 goes offline while the remaining events arrive')
        nodes[2].online = False
        for r in records[half:]: deliver(client, r, nodes[0]); settle(nodes)
        table(nodes)
        print('7) Node 2 returns and node 0 resends what it is missing')
        nodes[2].online = True
        for seq in sorted(set(nodes[0].store) - set(nodes[2].store)): nodes[0].send(nodes[0].store[seq], nodes[2].addr); settle(nodes, .1)
        settle(nodes); table(nodes)
        same = all(n.store == nodes[0].store for n in nodes) and len(nodes[0].store) == len(records)
        print('ALL THREE NODES HOLD THE SAME EVENT SET:', same)
        return same
    finally:
        for n in nodes: n.close()
        client.close()
