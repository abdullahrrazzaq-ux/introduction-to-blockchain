# Lab 10: Escrow State Machine

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Model a small contract where money is held until delivery or an agreed refund.

## Steps
1. Run: `python3 solution.py`
2. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
```
CREATED --deposit--> FUNDED --release--> RELEASED
   |                    |
   cancel               refund (both agree)
   v                    v
CANCELLED            REFUNDED
```

## Extension
The new `refund` works only in FUNDED state and only if buyer and seller both agree. A second refund is refused.

## Screenshot
Output of the executed notebook:

![Lab_10 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
