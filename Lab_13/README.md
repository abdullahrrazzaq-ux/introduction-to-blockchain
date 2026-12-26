# Lab 13: Merkle Benchmark

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Measure how long a Merkle root takes for different sizes.

## Steps
1. 100 items: `python3 solution.py --items 100`
2. 2,000 items: `python3 solution.py --items 2000`
3. 10,000 items: `python3 solution.py --items 10000`
4. Four sizes to CSV: `python3 solution.py --series --csv my_measurements.csv`
5. Show CSV: `head -n 5 my_measurements.csv`
6. Graph: run the graph cell in the notebook

## Result
| Items | All digests | Merkle root |
|---|---|---|
| 100 | 3,200 bytes | 32 bytes |
| 2,000 | 64,000 bytes | 32 bytes |
| 5,000 | 160,000 bytes | 32 bytes |
| 10,000 | 320,000 bytes | 32 bytes |

The times are in the CSV output above. They change on every run.

## Extension
The `--series` option adds the size 5,000 and writes a CSV file for the graph.

## Screenshot
Output of the executed notebook:

![Lab_13 output](screenshots/output.png)

Viva answers: [viva_answers.md](viva_answers.md)
