# FactoryTrace

An offline, educational, tamper-evident ledger that links a manufacturing batch to signed quality checks, movements and recalls.
All companies, batches, reports and identities are invented. **This is not a production blockchain.**

## Install and run (Ubuntu 22.04+ or Google Colab)

    sudo apt install -y python3 openssl     # Python 3.10+, no pip packages needed
    bash run_all.sh                            # tests, demo, toy consensus, benchmarks. Saves evidence/

## Commands

    export PYTHONPATH=src
    python3 -m factorytrace init
    python3 -m factorytrace register LOT-1
    echo "Synthetic report: pass" > report.txt
    python3 -m factorytrace approve LOT-1 --cert CERT-1 --document report.txt
    python3 -m factorytrace dispatch LOT-1
    python3 -m factorytrace receive LOT-1
    python3 -m factorytrace trace LOT-1
    python3 -m factorytrace verify CERT-1 --document report.txt
    python3 -m factorytrace revoke LOT-1 --cert CERT-1 --note "equipment fault"
    python3 -m factorytrace recall LOT-1
    python3 -m factorytrace audit
    python3 -m factorytrace anchor       # save the head hash somewhere else
    python3 -m factorytrace peers        # three localhost nodes

Other commands: `reject`, `load-sample`, `consensus`, `benchmark`, `demo`.
Try a refusal: `python3 -m factorytrace approve LOT-2 --cert C2 --document report.txt --actor LOG-A-01`

## Folders

| Path | Content |
|---|---|
| `src/factorytrace/` | source code |
| `tests/` | 29 automated tests, including AT-01 to AT-11 |
| `data/sample_events.json` | 10 invented batches, 7 QC certificates |
| `docs/` | report, requirements, architecture, threats, comparison, deployment, viva notes, work log |
| `evidence/` | real output of `run_all.sh` |
| `runtime/` | created on your computer: ledger, private keys, private reports. Ignored by git |

## Limitations

1. The keys of all actors sit on one computer, so this shows signature checking, not real separation of people.
2. A hash chain alone does not notice if the newest events are cut off. Compare with an external head hash (`audit --expected-head`).
3. The three peers copy events. They do not reach consensus. If two valid events compete, each node keeps the first one it saw.
4. PoW and PoS are separate toy models and do not protect the ledger.
5. Timestamps come from the actor's own computer.

## Libraries, sources and AI assistance

Python standard library, SQLite and OpenSSL only. The hashing, Merkle and block conventions follow the course labs.
AI assistance: Claude (Anthropic) was used to write code, tests and documentation from the project brief.

## Screenshots

Images of the executed notebook output, one part per image.

![01_tests](evidence/screenshots/01_tests.png)

![02_demo_setup_and_refusals](evidence/screenshots/02_demo_setup_and_refusals.png)

![03_demo_trace_revoke_recall](evidence/screenshots/03_demo_trace_revoke_recall.png)

![04_demo_tamper_and_peers](evidence/screenshots/04_demo_tamper_and_peers.png)

![05_consensus_benchmark](evidence/screenshots/05_consensus_benchmark.png)

![06_benchmark_chart](evidence/screenshots/06_benchmark_chart.png)

![07_manual_commands](evidence/screenshots/07_manual_commands.png)

