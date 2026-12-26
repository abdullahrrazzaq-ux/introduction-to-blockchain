# FactoryTrace technical report

**Course:** Introduction to Blockchain

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

## 1. Summary
FactoryTrace is a local Python program that records what happens to a manufacturing lot: creation, quality decision, dispatch, receipt, certificate revocation and recall. Every request is signed with OpenSSL, checked against a role, checked against a state machine and then linked to the previous event with SHA-256. Requirements are in `01_requirements.md` and the design is in `02_architecture.md`.

## 2. What was built

| Brief requirement | Where | Evidence |
|---|---|---|
| 10+ batches, 5+ certificates | `data/sample_events.json` | 10 batches, 7 certificates, demo step 1 |
| signed, role-bound events | `ledger.py`, `crypto.py` | demo steps 3 and 4 |
| state machine | `workflow.py` | demo steps 5 and 6 |
| hash chain and Merkle proofs | `ledger.py`, `merkle.py` | demo steps 7 and 8 |
| three localhost nodes | `peers.py` | demo step 8 |
| PoW and PoS models | `consensus.py` | `evidence/consensus.csv` |
| benchmarks | `bench.py` | `evidence/benchmark.csv` |

## 3. Test report
29 automated tests passed and the demo passed 16 of 16 checks. Full output: `evidence/test_results.txt` and `evidence/demo_transcript.txt`.

| ID | Result | ID | Result |
|---|---|---|---|
| AT-01 register | pass | AT-07 replay | pass |
| AT-02 QC approval | pass | AT-08 changed payload | pass |
| AT-03 logistics approval refused | pass | AT-09 revocation | pass |
| AT-04 early dispatch refused | pass | AT-10 three nodes agree | pass |
| AT-05 full trace | pass | AT-11 benchmarks | pass |
| AT-06 changed history found | pass | AT-12 clean Ubuntu run | pass (fresh unzip on Ubuntu 24.04), instructor can repeat |

## 4. Benchmarks

| Events | Append (ms each) | Hash and rules audit (ms) | Full audit with signatures (ms) | Trace with index (ms) | Trace by full scan (ms) | Database (KiB) |
|---|---|---|---|---|---|---|
| 100 | 7.983 | 0.899 | 331.636 | 0.015 | 0.265 | 124 |
| 500 | 7.803 | 4.581 | 1598.727 | 0.014 | 1.409 | 580 |
| 1,000 | 7.567 | 9.130 | 3135.476 | 0.014 | 3.003 | 1,116 |

![Benchmark chart](../evidence/benchmark_chart.svg)

Machine and method are in `evidence/benchmark_environment.txt`. If you run `run_all.sh` on another machine, update this table from the new CSV.

What the results show:
1. Audit time grows in a straight line, about 10 times from 100 to 1,000 events.
2. Signature checking takes almost all of the full audit, because the program starts OpenSSL once for every event. A crypto library inside Python would be faster.
3. Tracing one lot stays almost constant with an index.
4. These are local timings. They are not blockchain transactions per second.

## 5. PoW and PoS results
Mean PoW attempts over 8 trials were 9.1, 136.4, 2,586.6 and 67,564.5 for difficulty 1 to 4. Theory gives 16, 256, 4,096 and 65,536. With only 8 trials, large differences from theory are normal. In 10,000 PoS draws, stakes of 50, 30 and 20 were chosen 51.2%, 29.6% and 19.2% of the time.

## 6. Peer experiment
All three nodes ended with the same 37 events. The run also showed duplicates being ignored, a changed event being refused, a forged event failing its signature, a node missing events while offline and catching up later, and two signed events competing for one position. In that last case each node simply keeps the first event it saw. This is why propagation is not consensus.

## 7. Security findings
See `03_threat_model.md`. The main limitation is that removing the newest events is not visible without a head hash stored outside the system.

## 8. Is a blockchain justified here?
For one factory, no. A signed database with an external anchor gives the same benefit with less work. For several companies that share control and do not trust one operator, a permissioned ledger is reasonable. See `04_comparison.md`.

## 9. Limitations
All keys are on one computer, timestamps are claimed by the actor, there is one ledger writer, consensus is only modeled, and nothing here is a legal certification.
