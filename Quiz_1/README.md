# Quiz 1: Lab-Based PBL Quiz (Labs 01 to 05)

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Run any question with `python3 <file>`. Full output: [terminal_output.txt](terminal_output.txt). Generated files: [artifacts](artifacts).

## Q1. Conflicting certificate registries

| Seq | Classification |
|---|---|
| 1 | match |
| 2 | event changed (C-102 to C-109) and authority changed (Registrar to Employer) |
| 3 | match |
| 4 | missing in employer copy |
| 5 | missing in registrar copy |

**Authoritative status:** C-101 is revoked. C-102 is valid. C-103 is valid. C-109 was never issued.

Only the registrar may issue or revoke. So the employer rows 2 and 5 have no effect: C-109 is not a real certificate and C-102 is not revoked. The missing row 4 in the employer copy does not cancel C-103.

**Consensus?** No. The copies differ at sequence 2, 4 and 5, and there was no process in which both sides checked and agreed on events. We can decide the status only because the policy names one authority. Even two equal copies would show replication, not consensus.

Code: [q1_registry_conflict.py](q1_registry_conflict.py)

![Q1 output](screenshots/q1_output.png)

## Q2. Transaction admission under conflicting order

| Order | Accepted | Final A | Final B | Final C |
|---|---|---|---|---|
| Original | T1, T2, T4, T7 | 25 | 10 | 65 |
| T2 before T1 | T1 only | 30 | 70 | 0 |

**Why the results differ:** B starts with 20. If T2 comes first, B cannot pay 60. C then receives nothing, so T4 also fails. In the original order T4 gives A more money, so T7 works. In the exchanged order A has only 30, so T7 fails.

T3 is rejected, so it does not use up nonce 2. That is why T7 may use nonce 2 in the original order. T5 fails because A already used nonce 1.

**(b)** Block 1 holds T1, T2 and T4. Block 2 holds T7. The original chain is valid. Changing the amount in block 1 is detected.

**(c)** After all hashes are computed again, the integrity validator says **True** for the forged chain. But T1 now moves 500 while A has only 80, and replaying the rules finds this. So the validator proves only that hashes and links fit together. It does not prove permission, because there are no signatures, and it does not prove correct balances. The changed tip hash helps only if someone kept the original tip hash.

Code: [q2_transactions.py](q2_transactions.py)

![Q2 output](screenshots/q2_output.png)

## Q3. Byte-level integrity dispute

**(a)** Export A has 11 bytes and export B has 12 bytes. The extra byte is `0a`, the LF newline, which most editors do not show. Python and `sha256sum` agree on both files. The two digests differ in **139 of 256 bits**. One changed byte changes about half of the bits, which is normal for SHA-256.

**(b)**

| Tree | Root (first 16 characters) | Nodes that changed |
|---|---|---|
| Original | `33c02ddc8a7bb7b6` | |
| Events 2 and 3 exchanged | `a93839220d8a92f4` | H1, H2, H01, H23, root |
| Event 4 replaced | `19cbb723e3d3c43c` | H3, H23, root |

The exchange keeps the same four leaf hashes but in other positions, so the root commits to order as well as content. Replacing event 4 changes only its path to the root, and H01 stays the same. All full digests are in the output.

**(c)** The claim is wrong. In the experiment, a stranger who only typed the four texts got exactly the same root, without any registrar key. A matching root proves the same content in the same order. To prove that the registrar approved it, the registrar must sign the root or the events, and we must trust the public key.

Code: [q3_merkle.py](q3_merkle.py)

![Q3 output](screenshots/q3_output.png)

## Q4. Inconsistent peer observations

**(a) Full ring**

| Peer | Accepted | Duplicate | Rejected | Forwarded |
|---|---|---|---|---|
| P0 | 3 | 1 | 1 (M5) | 3 |
| P1 | 3 | 0 | 1 (M3) | 3 |
| P2 | 3 | 2 | 0 | 3 |
| P3 | 3 | 1 | 0 | 3 |

All peers end with ISSUE C-301, REVOKE C-301 and ISSUE C-399.

**(b) P2 to P3 disabled**

| Peer | Receipt history | Missing |
|---|---|---|
| P0 | ISSUE C-301, REVOKE C-301 | ISSUE C-399 |
| P1 | ISSUE C-301, REVOKE C-301 | ISSUE C-399 |
| P2 | all three | nothing |
| P3 | REVOKE C-301 | ISSUE C-301, ISSUE C-399 |

P3 knows that C-301 was revoked but never saw it issued. M4 still reaches everyone because it starts at P3 and does not need the broken link. The run ends: each peer forwards a message only once, the program waits until the network is silent, and the output shows 0 peer threads alive.

**(c)** No. M3 was rejected only because its ID did not fit the text. M6 had the same text, ISSUE C-399, with a freshly computed ID, and every peer in the full ring accepted it. Nobody checked who sent it. So a matching ID shows that the text is complete, not that it was authorized. Equal histories show that messages arrived, not that peers voted or agreed. Signatures and a consensus rule are missing.

Code: [q4_udp_peers.py](q4_udp_peers.py)

![Q4 output](screenshots/q4_output.png)

## Q5. Competing Proof-of-Work claims

**(a)** Attempts (nonce + 1). Nonces, digests and times are in the output and in `q5_runs.csv`.

| Difficulty | C-410 | C-411 | C-412 | Mean | Theory |
|---|---|---|---|---|---|
| 2 | 257 | 988 | 201 | 482.0 | 256 |
| 3 | 4,142 | 12,089 | 6,182 | 7,471.0 | 4,096 |
| 4 | 219,095 | 37,119 | 11,805 | 89,339.7 | 65,536 |

The mean grows strongly with difficulty. Three runs per level are few, so the means are not close to theory.

**(b)** Winning nonce 4141 for C-410 at difficulty 3:

| Header | Meets target | Matches stored digest |
|---|---|---|
| original | yes | yes |
| data changed to C-499 | no | no |
| previous_hash changed to def456 | no | no |

**(c)** Both claims are wrong.
1. In my own nine runs, C-412 at difficulty 4 needed 11,805 attempts and C-411 at difficulty 3 needed 12,089. Higher difficulty means more attempts on average, not in every run.
2. I mined the forged block C-499 again and found nonce 182. Its digest starts with 000, so it meets the target, but it is not the original block. To show that a block is unchanged, we must also compare its digest with the trusted stored digest.

Code: [q5_pow.py](q5_pow.py)

![Q5 output](screenshots/q5_output.png)

