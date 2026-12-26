#!/usr/bin/env bash
# One command: checks tools, runs all tests, the demo, toy consensus and benchmarks, and saves evidence.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH=src PYTHONUNBUFFERED=1
command -v openssl >/dev/null || { echo "Install openssl: sudo apt install openssl"; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ needed"'
mkdir -p evidence
echo "### TESTS";     python3 -m unittest discover -s tests -v 2>&1 | tee evidence/test_results.txt
echo "### DEMO";      python3 -m factorytrace demo | tee evidence/demo_transcript.txt
echo "### CONSENSUS"; python3 -m factorytrace consensus | tee evidence/consensus_output.txt
echo "### BENCHMARK"; python3 -m factorytrace benchmark | tee evidence/benchmark_output.txt
echo "ALL STEPS FINISHED. See evidence/"
