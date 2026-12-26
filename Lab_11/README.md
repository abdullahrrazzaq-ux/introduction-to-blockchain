# Lab 11: UTXO and Account Models

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Compare Bitcoin-like outputs with Ethereum-like accounts.

## Steps
1. Run: `python3 solution.py`
2. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Model | Before | Payment | Fee | After |
|---|---|---|---|---|
| UTXO | Alice: one output of 1000 | 700 to Bob | 50 | Bob 700, Alice change 250 |
| Account | Alice 1000, Bob 0 | 700 to Bob | 10 | Alice 290, Bob 700, Alice nonce 1 |

UTXO check: 700 + 250 + 50 = 1000

## Extension
Payment is 700 in both models. The change is 250 and Alice keeps 290 in the account model.

## Screenshot
Output of the executed notebook:

![Lab_11 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
