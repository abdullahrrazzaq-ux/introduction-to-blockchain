# Lab 08: Unit Tests for Hash Chains

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Use six automatic tests to check that good chains pass and changed chains fail.

## Steps
1. All tests: `python3 solution.py 2>&1`
2. Only the tamper test: `python3 solution.py ReviewTests.test_tamper_rejected 2>&1`
3. Only the length test: `python3 solution.py ReviewTests.test_chain_length 2>&1`
4. Syntax check: `python3 -m py_compile solution.py && echo "syntax OK"`

## Result
| Test | Checks |
|---|---|
| valid_chain | good chain is accepted |
| tamper_rejected | changed event is found |
| broken_link_rejected | wrong previous_hash is found |
| hash_is_repeatable | same input gives same hash |
| chain_length (new) | chain has 3 blocks |
| genesis_previous_hash (new) | first block points to 64 zeros |

## Extension
I added two tests: chain length and the genesis previous hash. Six tests run in total.

## Screenshot
Output of the executed notebook:

![Lab_08 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
