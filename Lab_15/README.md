# Lab 15: Certificate Ledger CLI

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

A small command-line project that issues, revokes, verifies and audits certificates.

## Steps
1. Built-in demo: `python3 solution.py demo`
2. Create ledger: `python3 solution.py init --file class_ledger.json`
3. Issue: `python3 solution.py issue DEMO-101 --file class_ledger.json`
4. Verify: `python3 solution.py verify DEMO-101 --file class_ledger.json`
5. Revoke with a reason: `python3 solution.py revoke DEMO-101 --reason "Sample administrative correction" --file class_ledger.json`
6. Verify again: `python3 solution.py verify DEMO-101 --file class_ledger.json`
7. Audit: `python3 solution.py audit --file class_ledger.json`
8. Look at the stored file: `python3 -m json.tool class_ledger.json | head -n 45`

## Result
| Command | Status of DEMO-101 |
|---|---|
| issue | ISSUED |
| revoke | REVOKED |
| audit | all hashes and links match |

`block 0: ISSUE [hash0] -> block 1: REVOKE + reason [previous_hash = hash0]`

To run the notebook a second time, delete `class_ledger.json` first, because `init` does not overwrite files.

## Extension
The `--reason` option stores the revocation reason inside the event, so the hash protects it too.

## Screenshot
Output of the executed notebook:

![Lab_15 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
