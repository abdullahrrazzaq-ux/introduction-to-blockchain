#!/usr/bin/env python3
"""Lab 01 step 4: show the schema and rows stored inside the SQLite file."""
import sqlite3, sys
path=sys.argv[1] if len(sys.argv)>1 else 'week01_ledger.sqlite'
con=sqlite3.connect(path)
print('SCHEMA:')
for (sql,) in con.execute("SELECT sql FROM sqlite_master WHERE type='table'"): print(' ',sql)
print('ROWS (SELECT ... ORDER BY seq):')
for row in con.execute('SELECT seq,event,approved_by FROM events ORDER BY seq'): print(' ',row)
print('ROW COUNT:',con.execute('SELECT COUNT(*) FROM events').fetchone()[0])
con.close()
