"""Merkle root and inclusion proofs over hex digests (week 3 convention: odd leaf is duplicated)."""
import hashlib

def _pair(a, b): return hashlib.sha256(bytes.fromhex(a) + bytes.fromhex(b)).hexdigest()

def _up(row):
    if len(row) % 2: row = row + [row[-1]]
    return row, [_pair(row[i], row[i+1]) for i in range(0, len(row), 2)]

def root(leaves):
    if not leaves: raise ValueError('no leaves')
    row = list(leaves)
    while len(row) > 1: _, row = _up(row)
    return row[0]

def proof(leaves, index):
    """List of (side, sibling hash) needed to climb from one leaf to the root."""
    row, path = list(leaves), []
    while len(row) > 1:
        full, nxt = _up(row)
        path.append(('L' if index % 2 else 'R', full[index ^ 1]))
        row, index = nxt, index // 2
    return path

def check(leaf, path, expected_root):
    h = leaf
    for side, sib in path: h = _pair(sib, h) if side == 'L' else _pair(h, sib)
    return h == expected_root
