# Lab 05: Proof-of-Work Search

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Search for a nonce that gives a hash with leading zeros.

## Steps
1. Difficulty 1: `python3 solution.py --difficulty 1`
2. Difficulty 2: `python3 solution.py --difficulty 2`
3. Difficulty 3 with C-010: `python3 solution.py --difficulty 3 --data "issue certificate C-010"`
4. Difficulty 3 with C-011: `python3 solution.py --difficulty 3 --data "issue certificate C-011"`
5. Difficulty 3 with C-012: `python3 solution.py --difficulty 3 --data "issue certificate C-012"`
6. Difficulty 4: `python3 solution.py --difficulty 4`

## Result
| Difficulty | Data | Nonce | Attempts |
|---|---|---|---|
| 1 | C-001 | 47 | 48 |
| 2 | C-001 | 161 | 162 |
| 3 | C-010 | 233 | 234 |
| 3 | C-011 | 4,721 | 4,722 |
| 3 | C-012 | 1,278 | 1,279 |
| 4 | C-001 | 54,708 | 54,709 |

Each extra zero needs about 16 times more attempts on average, but single runs vary.

## Extension
The `--data` option lets me mine three different headers at difficulty 3. Each one has a different winning nonce.

## Screenshot
Output of the executed notebook:

![Lab_05 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
