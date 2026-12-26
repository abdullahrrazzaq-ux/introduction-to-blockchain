# Lab 07: Public, Private and Consortium Permissions

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Compare who may read, submit and approve in three network types.

## Steps
1. Public: `python3 solution.py --network public`
2. Private: `python3 solution.py --network private`
3. Consortium: `python3 solution.py --network consortium`

## Result
| Request | Public | Private | Consortium |
|---|---|---|---|
| Alice submit | ALLOW | DENY | DENY |
| Bob approve | DENY | DENY | DENY |
| Registrar submit | ALLOW | ALLOW | ALLOW |
| Employer approve | DENY | DENY | ALLOW |
| Auditor read | ALLOW | ALLOW | ALLOW |
| Auditor submit | DENY | DENY | DENY |
| Auditor approve | DENY | DENY | DENY |

**Membership policy:** a new member joins after two existing institutions approve, the identity is checked, and the decision is logged.

## Extension
The Auditor has only the read permission in all three networks.

## Screenshot
Output of the executed notebook:

![Lab_07 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
