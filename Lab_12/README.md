# Lab 12: Replay Defense

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Show how a repeated instruction steals money and how a nonce stops it.

## Steps
1. Run: `python3 solution.py`
2. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Ledger | After the same 40 transfer is sent twice |
|---|---|
| Unsafe | Alice 20, Bob 80 |
| With nonce | Alice 60, Bob 40 |

**Threat model:** attacker repeats or edits a request. Asset: the balance. Weakness: no nonce, no account check. Fix: nonce, account check, and signatures in a real system.

## Extension
The safer ledger checks that sender and recipient exist. A payment to Mallory is refused and no balance changes.

## Screenshot
Output of the executed notebook:

![Lab_12 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
