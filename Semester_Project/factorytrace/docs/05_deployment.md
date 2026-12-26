# Deployment and operator guide

1. Ubuntu 22.04 or newer: `sudo apt install -y python3 openssl unzip`
2. Unzip the project and open the folder: `cd factorytrace`
3. Run everything: `bash run_all.sh`. It must end with `ALL STEPS FINISHED`.

## Daily operation
| Task | Command |
|---|---|
| check integrity | `python3 -m factorytrace audit` |
| save an anchor (write it down elsewhere) | `python3 -m factorytrace anchor` |
| check against the anchor | `python3 -m factorytrace audit --expected-head <hash>` |
| back up | copy the `runtime/` folder, keep `private/` separate |

## Problems
| Message | Meaning |
|---|---|
| `Run init first` | no ledger in the chosen folder |
| `refusing to overwrite` | a ledger already exists. Use `--home another_folder` |
| `openssl not found` | `sudo apt install openssl` |
| `invalid signature` | wrong key, or the request changed after signing |

## Checklist before release
- [x] `bash run_all.sh` passes from a fresh unzip on Ubuntu 24.04 (AT-12)
- [x] no `.pem` file and no `runtime/` folder in the ZIP or repository
- [x] evidence comes from a real run. The machine is listed in `evidence/benchmark_environment.txt`
- [x] AI and library disclosure in README is correct
