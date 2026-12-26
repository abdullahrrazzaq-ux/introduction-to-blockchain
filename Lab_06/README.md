# Lab 06: Stake-Weighted Validator Selection

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Choose validators at random, weighted by stake.

## Steps
1. 2,000 rounds: `python3 solution.py`
2. 10,000 rounds: `python3 solution.py --rounds 10000`
3. With slashing: `python3 solution.py --slash`

## Result
| Validator | Stake | Expected | Stake after slashing | Expected after slashing |
|---|---|---|---|---|
| Amina | 50 | 45.45% | 30 | 33.33% |
| Bilal | 30 | 27.27% | 30 | 33.33% |
| Chen | 20 | 18.18% | 20 | 22.22% |
| Dalia | 10 | 9.09% | 10 | 11.11% |

## Extension
I added Dalia with 10 stake. The total becomes 110, so the share of everybody else gets smaller.

## Screenshot
Output of the executed notebook:

![Lab_06 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
