# Lab 04: Four-Peer UDP Broadcast

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Send one message around four real local sockets and reject a changed message.

## Steps
1. Normal run: `python3 solution.py`
2. Send a changed message too: `python3 solution.py --tamper`
3. List UDP sockets (the tool may be missing on Colab): `command -v ss >/dev/null && ss -lun | head || echo "ss is not installed here"`

## Result
`P0 -> P1 -> P2 -> P3 -> P0`

| Peer | Receives | Repeated message |
|---|---|---|
| 0 to 3 | ISSUE C-001 once | ignored by the seen set |

## Extension
NODE_COUNT is 4 and the next peer is `(i+1) % NODE_COUNT`. All four peers receive the message once.

## Screenshot
Output of the executed notebook:

![Lab_04 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
