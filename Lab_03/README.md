# Lab 03: SHA-256 and Merkle Trees

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Compare Python hashes with sha256sum and build a four-leaf Merkle tree.

## Steps
1. Hash the first text: `python3 solution.py --text "Certificate C-001"`
2. Same file with the Linux tool: `sha256sum hash_sample.txt`
3. Change one character: `python3 solution.py --text "Certificate C-002"`
4. Linux tool again: `sha256sum hash_sample.txt`

## Result
```
            ROOT = H(H01 + H23)
           /                  \
   H01 = H(H0+H1)       H23 = H(H2+H3)
    /       \            /        \
   H0        H1         H2         H3
issue C-001 issue C-002 revoke C-001 issue C-003
```

## Extension
I added a fourth record, issue C-003. Four leaves form a balanced tree, so no leaf has to be copied.

## Screenshot
Output of the executed notebook:

![Lab_03 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
