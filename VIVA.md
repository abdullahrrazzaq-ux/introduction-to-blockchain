# Viva questions and answers

**Name:** Abdullah Razzaq  |  **Class:** BSCS 8  |  **Registration No.:** 132251044

Course: Introduction to Blockchain

## Lab 01: SQLite Ledgers and Conflicting Copies

**Q1. Who can correct the record?**

Only the organization that the written policy names as the authority, here the Registrar. It should add a new correcting event and not change the old one.

**Q2. Do multiple copies make a blockchain?**

No. Copies can disagree. A blockchain also needs rules for validation, ordering and agreement.

**Q3. When is a registrar database better?**

When one trusted office issues all records. A normal database is simpler and cheaper.

## Lab 02: Transactions, Blocks and Integrity

**Q1. What is the difference between submitted and confirmed?**

Submitted means someone asked for it. Confirmed means it passed the rules and is inside an accepted block.

**Q2. Why keep previous_hash?**

It joins each block to the one before it. If an old block changes, the link no longer matches.

**Q3. Does hashing prove the sender approved the transfer?**

No. Anyone can compute a hash. Approval needs a digital signature.

## Lab 03: SHA-256 and Merkle Trees

**Q1. Why is a digest not encryption?**

Encrypted data can be opened with a key. A hash has no key and is not made to be reversed.

**Q2. Does a hash prove who issued the record?**

No. It only fixes the content. The issuer is shown by a signature with a trusted key.

**Q3. What does an extra newline do?**

It adds one byte to the file, so the whole hash changes.

## Lab 04: Four-Peer UDP Broadcast

**Q1. Does broadcasting create an accepted block?**

No. It only delivers a message. Accepting a block needs validation and consensus.

**Q2. Why keep a set of seen messages?**

Without it the message would travel around the ring forever.

**Q3. Why does a checksum not prove the sender?**

The attacker can write a new message and compute its hash too.

## Lab 05: Proof-of-Work Search

**Q1. Why is checking cheaper than finding?**

Checking needs one hash. Finding needs many tries until one hash fits.

**Q2. Why does a network adjust difficulty?**

Computing power changes. Difficulty is adjusted so blocks still arrive at about the planned speed.

**Q3. Does this prove Bitcoin is secure?**

No. There is no network, no competition, no rewards and no real consensus here.

## Lab 06: Stake-Weighted Validator Selection

**Q1. What do validators do besides being selected?**

They check blocks and transactions, vote on them and help to make them final.

**Q2. Does stake replace transaction checks?**

No. An invalid transaction stays invalid, even from the biggest validator.

**Q3. How is Ethereum different?**

Ethereum uses time slots, committees, signed votes, finality and real slashing rules. Our program is only a weighted lottery.

## Lab 07: Public, Private and Consortium Permissions

**Q1. Does a public chain give unlimited write access?**

No. Anyone may send a transaction, but it must follow the rules and pay any fee before it is accepted.

**Q2. Can one company run a consortium alone?**

Not really. A consortium means several organizations share control. With one company it is a private network.

**Q3. Why are secure identities needed?**

Otherwise anybody could type the name Registrar and get its rights.

## Lab 08: Unit Tests for Hash Chains

**Q1. Why run negative tests?**

To show that the program refuses bad data. A validator that always says yes would pass the positive tests.

**Q2. Do six tests prove consensus?**

No. There are no peers, delays or attackers in these tests.

**Q3. Which earlier weeks are used?**

Weeks 2 and 3 for blocks and hashes. Week 4 shows network risks and Week 7 shows permissions.

## Lab 09: OpenSSL Signatures

**Q1. Can the public key sign?**

No. Only the private key signs. The public key only checks.

**Q2. Does a valid signature prove legal authority?**

No. It proves that a certain key was used. We still have to know who owns the key.

**Q3. Why connect public keys to identities?**

An attacker can make his own key pair and his signature will verify too. We need a trusted link between key and person.

## Lab 10: Escrow State Machine

**Q1. What is different on a real chain?**

Many nodes run the contract, users pay gas, and signatures show who sent the transaction.

**Q2. Who confirms delivery?**

The code cannot see the real world. A trusted oracle or a dispute process must report it.

**Q3. Why are bugs and upgrades difficult?**

The contract may hold real money and its code is hard to change after deployment.

## Lab 11: UTXO and Account Models

**Q1. What is a UTXO?**

An output that was received and not spent yet. It can be used once as an input.

**Q2. How is change shown?**

As a new output that goes back to the sender.

**Q3. Why does Ethereum use nonces?**

They keep the transactions of one sender in order and stop the same transaction from running twice.

## Lab 12: Replay Defense

**Q1. Does a nonce prove the sender?**

No. It only stops repeats. A signature proves which key sent it.

**Q2. Replay or double-spend?**

Replay runs the same accepted instruction again. Double-spend uses the same money in two different payments.

**Q3. Why does hashing not stop phishing?**

Phishing tricks a person into giving away a key or approving something. A hash cannot protect against that.

## Lab 13: Merkle Benchmark

**Q1. What is the data availability problem?**

A root is only a short fingerprint. If the original records are missing, nobody can check or rebuild them.

**Q2. Why can a hashed student ID leak information?**

There are few possible IDs. An attacker can hash all of them and compare.

**Q3. What limits real chain throughput?**

Block size, network speed, consensus, execution cost and hardware.

## Lab 14: Off-Chain Credentials

**Q1. Does a matching commitment prove the issuer?**

No. It proves that the record matches what was stored. The issuer must be checked separately.

**Q2. Should grades be public on a chain?**

No, grades are private. Only a commitment should be published.

**Q3. What does a revocation appeal need?**

A responsible authority, dated status changes, proof, and a clear way to complain and correct mistakes.

## Lab 15: Certificate Ledger CLI

**Q1. Can someone with full file access rewrite history?**

Yes. They can change everything and compute all hashes again. Signatures and copies held by others are needed.

**Q2. Why is a role label not authentication?**

It is only text. Anyone can type it.

**Q3. When is a signed database log better?**

When one trusted issuer manages all records and there is no need for shared control.

## Lab 16: Capstone Quality Report

**Q1. What does automation cover least?**

Governance, identity, privacy and what users really need. People must review these.

**Q2. How do we know it is not ready for production?**

The actor is only a text label and the JSON file can be edited. There are no signatures, no several nodes and no backup plan.

**Q3. When is a blockchain better than a database?**

When several independent organizations share records, do not trust one operator, and the extra cost is worth it.

## Semester project: FactoryTrace

**Why not a signed central database?** For one company it is actually better. A shared ledger helps only when several companies do not want to trust one operator.

**When does a hash chain fail?** When the attacker can rewrite every block and recompute every hash, or cut the newest blocks. I need signatures and a head hash stored outside.

**SHA-256 or signature?** Anyone can compute a hash, so it shows only that data did not change. A signature needs the private key, so it also shows which key approved it.

**What is real and what is toy?** SHA-256, Merkle proofs and OpenSSL signatures are real. PoW, PoS and the three-peer network are teaching models.

**How is logistics stopped from approving?** The key LOG-A-01 has the role logistics, and that role does not include QC_APPROVED. If they claim to be QC-A-01, the signature check fails because they do not have that private key.

**UTXO or account model?** Bitcoin spends whole outputs once. Ethereum changes the state of an account. My batch with a changing state is closer to Ethereum.

**100 or 1,000 events?** A full audit reads every event, so time grows about 10 times. Tracing one batch stays almost constant because of the database index.

**How would a real manufacturer manage keys?** Hardware modules, one key per person, rotation, a list of revoked keys, backups on several sites, and legal retention rules.
