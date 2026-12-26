"""Hashing and OpenSSL signatures (weeks 3 and 9). Real cryptography, toy key management."""
import hashlib, json, os, subprocess, tempfile
from pathlib import Path

def canonical(obj) -> bytes:
    """One fixed byte form for an object, so everybody computes the same hash."""
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def hash_obj(obj) -> str:
    return sha256(canonical(obj))

def hash_file(path) -> str:
    return sha256(Path(path).read_bytes())

def _openssl(args, data=None):
    try:
        return subprocess.run(['openssl', *map(str, args)], input=data, capture_output=True)
    except FileNotFoundError:
        raise RuntimeError('openssl not found. Install it with: sudo apt install openssl')

def generate_key(private_path: Path, public_path: Path):
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    r = _openssl(['genpkey', '-algorithm', 'EC', '-pkeyopt', 'ec_paramgen_curve:P-256', '-out', private_path])
    if r.returncode: raise RuntimeError(r.stderr.decode())
    os.chmod(private_path, 0o600)
    r = _openssl(['pkey', '-in', private_path, '-pubout', '-out', public_path])
    if r.returncode: raise RuntimeError(r.stderr.decode())

def sign(obj, private_path) -> str:
    r = _openssl(['dgst', '-sha256', '-sign', private_path], canonical(obj))
    if r.returncode: raise RuntimeError('signing failed: ' + r.stderr.decode())
    return r.stdout.hex()

def verify(obj, signature_hex: str, public_path) -> bool:
    try: raw = bytes.fromhex(signature_hex)
    except (ValueError, TypeError): return False
    fd, name = tempfile.mkstemp(prefix='ft_sig_')
    try:
        with os.fdopen(fd, 'wb') as f: f.write(raw)
        return _openssl(['dgst', '-sha256', '-verify', public_path, '-signature', name], canonical(obj)).returncode == 0
    finally:
        os.unlink(name)
