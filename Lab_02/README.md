# Lab 02: Transactions, Blocks and Integrity

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Check balances before accepting transactions, put them in linked blocks, then tamper with one.

## Steps
1. Run normally: `python3 solution.py`
2. Run with tampering: `python3 solution.py --tamper`
3. Syntax check (no output means OK): `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Step | Alice | Bob |
|---|---|---|
| Start | 100 | 10 |
| Alice sends 60 | 40 | 70 |
| Bob sends 50 | 90 | 20 |

`GENESIS[hash0] -> BLOCK1[previous_hash = hash0, hash1]`

## Extension
Alice sends 60 instead of 25. Bob then has 70, so his 50 transfer is accepted. With 25 he had only 35 and it failed.

## Screenshot
Output of the executed notebook:

![Lab_02 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
