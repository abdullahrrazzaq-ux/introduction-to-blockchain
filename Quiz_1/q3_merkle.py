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
