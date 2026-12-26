#!/usr/bin/env python3
"""Lab 01 step 5: a simple conflict policy. Only the Registrar may add events.
Corrections are new events; old rows are never overwritten.
The actor is only a text label here, so this is NOT real authentication."""
AUTHORITY='Registrar'
ledger=[]
def submit(actor,event):
    if actor!=AUTHORITY:
        print(f'REJECTED: {actor} is not authorized -> {event}'); return False
    ledger.append((len(ledger)+1,event,actor))
    print(f'ACCEPTED: seq {len(ledger)} by {actor} -> {event}'); return True
submit('Registrar','Issue certificate C-002')
submit('Employer','Issue certificate C-999')
submit('Registrar','Correction: C-002 issue date corrected (see seq 1)')
print('FINAL LEDGER:')
for row in ledger: print(' ',row)
assert len(ledger)==2 and ledger[0][1]=='Issue certificate C-002'
print('PASS: unauthorized entry rejected; correction appended, history kept.')
