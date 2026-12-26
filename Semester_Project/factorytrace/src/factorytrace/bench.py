"""Benchmarks for synthetic histories (week 13). Local Python timings, not blockchain TPS."""
import csv, platform, sqlite3, statistics, tempfile, time
from pathlib import Path
from .ledger import Ledger

def build(home, total):
    """Create a valid signed history with exactly `total` events (genesis not counted)."""
    led, made, lot = Ledger.init(home), 0, 0
    while made < total:
        b, lot = f'LOT-B-{lot:05}', lot + 1
        for actor, ev, kw in (('MFG-A-01', 'BATCH_CREATED', {}), ('QC-A-01', 'QC_APPROVED', {'cert_id': f'CERT-{b}', 'document_hash': '0' * 64}),
                              ('LOG-A-01', 'DISPATCHED', {}), ('LOG-A-01', 'RECEIVED', {})):
            if made < total: led.submit(actor, ev, b, **kw); made += 1
    return led

def timed(fn, repeat):
    out = []
    for _ in range(repeat):
        t = time.perf_counter(); fn(); out.append(time.perf_counter() - t)
    return statistics.median(out)

def cpu():
    try: return next(l.split(':')[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
    except (OSError, StopIteration): return platform.processor() or 'unknown'

def run(out_dir, sizes=(100, 500, 1000)):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True); rows = []
    for n in sizes:
        with tempfile.TemporaryDirectory(prefix='ft_bench_') as tmp:
            t = time.perf_counter(); led = build(Path(tmp) / 'h', n); append = (time.perf_counter() - t) / n
            lot = f'LOT-B-{(n // 4) // 2:05}'
            row = {'events': n, 'append_ms_each': append * 1e3,
                   'hash_and_rules_audit_ms': timed(lambda: led.audit(signatures=False), 5) * 1e3,
                   'full_audit_with_signatures_ms': timed(led.audit, 1) * 1e3,
                   'indexed_trace_ms': timed(lambda: led.records(lot), 30) * 1e3,
                   'full_scan_trace_ms': timed(lambda: [r for r in led.records() if r['action'].get('batch_id') == lot], 5) * 1e3,
                   'db_kib': led.db.stat().st_size / 1024}
            led.close(); rows.append({k: round(v, 3) if isinstance(v, float) else v for k, v in row.items()}); print(rows[-1])
    with open(out / 'benchmark.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    (out / 'benchmark_environment.txt').write_text(
        f'CPU: {cpu()}\nOS: {platform.platform()}\nPython: {platform.python_version()}\nSQLite: {sqlite3.sqlite_version}\n'
        'Method: new signed ledger per size; audits use perf_counter; medians of 5 (rules audit, full scan), 30 (indexed trace) and 1 (signature audit) runs.\n')
    (out / 'benchmark_chart.svg').write_text(chart(rows))
    return rows

def chart(rows):
    """Two small bar charts, plain SVG, no extra library."""
    def panel(x0, key, title, color):
        top = max(r[key] for r in rows); s = f'<text x="{x0}" y="28" font-size="14" font-weight="bold">{title}</text>'
        for i, r in enumerate(rows):
            h = 180 * r[key] / top; x = x0 + i * 95
            s += f'<rect x="{x}" y="{240-h:.1f}" width="60" height="{h:.1f}" fill="{color}"/>'
            s += f'<text x="{x+30}" y="{234-h:.1f}" font-size="12" text-anchor="middle">{r[key]:,.1f}</text>'
            s += f'<text x="{x+30}" y="258" font-size="12" text-anchor="middle">{r["events"]}</text>'
        return s + f'<text x="{x0+125}" y="280" font-size="12" text-anchor="middle">events in ledger</text>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="680" height="295" font-family="sans-serif"><rect width="680" height="295" fill="white"/>'
            + panel(30, 'hash_and_rules_audit_ms', 'Hash and rules audit (ms)', '#2f6f9f')
            + panel(370, 'full_audit_with_signatures_ms', 'Full audit with signatures (ms)', '#b5562b') + '</svg>')
