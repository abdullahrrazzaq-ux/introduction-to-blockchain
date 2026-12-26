# Viva notes (short answers in simple words)

**Why not a signed central database?** For one company it is actually better. A shared ledger helps only when several companies do not want to trust one operator.

**When does a hash chain fail?** When the attacker can rewrite every block and recompute every hash, or cut the newest blocks. I need signatures and a head hash stored outside.

**SHA-256 or signature?** Anyone can compute a hash, so it shows only that data did not change. A signature needs the private key, so it also shows which key approved it.

**What is real and what is toy?** SHA-256, Merkle proofs and OpenSSL signatures are real. PoW, PoS and the three-peer network are teaching models.

**How is logistics stopped from approving?** The key LOG-A-01 has the role logistics, and that role does not include QC_APPROVED. If they claim to be QC-A-01, the signature check fails because they do not have that private key.

**UTXO or account model?** Bitcoin spends whole outputs once. Ethereum changes the state of an account. My batch with a changing state is closer to Ethereum.

**100 or 1,000 events?** A full audit reads every event, so time grows about 10 times. Tracing one batch stays almost constant because of the database index.

**How would a real manufacturer manage keys?** Hardware modules, one key per person, rotation, a list of revoked keys, backups on several sites, and legal retention rules.
