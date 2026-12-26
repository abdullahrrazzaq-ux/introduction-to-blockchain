# Lab 16: Capstone Quality Report

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Test the Lab 15 project automatically and write a JSON report.

## Steps
1. Run five checks: `python3 solution.py`
2. Read the report: `cat week16_quality_report.json`
3. Write a second report: `python3 solution.py --report final_quality.json`
4. Format it: `python3 -m json.tool final_quality.json | head -n 65`

## Result
| Check | Result |
|---|---|
| built-in demo | PASS |
| issuer decision | PASS |
| revocation | PASS |
| tamper detection | PASS |
| unknown certificate (new) | PASS |

**Still needs a human:** identity, privacy, stakeholder needs, design reasons, accessibility.

## Extension
The fifth check creates an empty ledger and confirms that an unknown certificate gives NOT FOUND. `week15_lab.py` is the Lab 15 program, included so that this lab runs alone.

## Screenshot
Output of the executed notebook:

![Lab_16 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
