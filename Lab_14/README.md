# Lab 14: Off-Chain Credentials

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Keep the certificate private, publish only a commitment, then test forgery and revocation.

## Steps
1. Run: `python3 solution.py`
2. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Test | Valid? |
|---|---|
| original | True |
| grade changed | False |
| issue date changed | False |
| original after revocation | False |

## Extension
I added `issue_date` before making the commitment, so changing the date is also detected. The commitment changes on every run because the nonce is random.

## Screenshot
Output of the executed notebook:

![Lab_14 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
