# Lab 09: OpenSSL Signatures

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Sign a message with a private key, verify it with the public key, then change the message.

## Steps
1. Check OpenSSL: `openssl version`
2. Default message: `python3 solution.py`
3. My own message: `python3 solution.py --message "College-A issued MOCK-2026-005"`
4. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Message | Result |
|---|---|
| original | Verified OK |
| changed after signing | Verification failure |

`message -> SHA-256 -> sign with private key -> signature -> verify with public key`

## Extension
The `--message` option signs any made-up text. Every run creates new temporary keys.

## Screenshot
Output of the executed notebook:

![Lab_09 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
