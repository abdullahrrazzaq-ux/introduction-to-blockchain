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
