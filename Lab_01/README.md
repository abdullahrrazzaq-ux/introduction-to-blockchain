# Lab 01: SQLite Ledgers and Conflicting Copies

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Save four events in a real database, then change one copy and see the conflict.

## Steps
1. Run the main program: `python3 solution.py`
2. Check that the files exist: `ls -lh week01_ledger.sqlite week01_ledger.csv`
3. Read the CSV: `cat week01_ledger.csv`
4. Create independent files: `python3 solution.py --database alternate.sqlite --export alternate.csv`
5. Look inside the database: `python3 inspect_sql.py week01_ledger.sqlite`
6. Try a conflict policy: `python3 conflict_policy_demo.py`

## Result
| seq | Registrar copy | Employer copy | Result |
|---|---|---|---|
| 1 | Issue C-001 | Issue C-001 | same |
| 2 | Issue C-002 | Issue C-999 | **conflict** |
| 3 | Revoke C-001 | Revoke C-001 | same |
| 4 | Issue C-003 | Issue C-003 | same |

## Extension
I added a fourth event, C-003. The conflict on event 2 is still there, because more rows do not decide who is right.

## Screenshot
Output of the executed notebook:

![Lab_01 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
