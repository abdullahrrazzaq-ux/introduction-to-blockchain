# Requirements (M1)

## Problem
A batch passes through manufacturing, quality control and logistics. Each department keeps its own records, so a record can be changed later and nobody can prove which version is right. After a defect, the company cannot quickly show who approved the batch or where it went.

## Stakeholders and trust

| Stakeholder | Need | Trusted for | Not trusted for |
|---|---|---|---|
| Manufacturer | register and recall lots | creating its own lots | approving quality |
| Quality officer | certify lots | QC decisions | moving goods |
| Logistics operator | move certified lots | dispatch and receipt | approving quality |
| Auditor | check history | reading and verifying | writing anything |

Assumptions: the actor list is agreed before the genesis event, private keys stay with their owners, and one head hash is stored outside the system.

## Measurable objectives
1. At least 10 batches and 5 signed certificates run end to end.
2. 100% of the refused requests in the tests leave the ledger unchanged.
3. An edit to any stored event is found by `audit`.
4. Three local nodes finish with the same event set.
5. Audit and lookup are measured at 100, 500 and 1,000 events.

## User stories

| ID | Story | Accepted when | Test |
|---|---|---|---|
| US-1 | As a manufacturer I register a lot so that it can be tracked | trace shows CREATED | AT-01 |
| US-2 | As a quality officer I approve a lot with my key | state is QC_APPROVED and audit passes | AT-02 |
| US-3 | As a manager I want only QC to approve | logistics approval is refused | AT-03 |
| US-4 | As logistics I must not ship unapproved goods | dispatch is refused | AT-04 |
| US-5 | As an auditor I see the full history of a lot | four events in order | AT-05 |
| US-6 | As an auditor I detect changed history | audit fails | AT-06 |
| US-7 | As a quality officer I revoke a wrong certificate | verify says REVOKED | AT-09 |
| US-8 | As a manufacturer I recall a lot without deleting history | old events remain, state RECALLED | `test_recall_keeps_history_and_blocks_repeat` |

## Non-functional requirements

| Requirement | How it is met |
|---|---|
| Offline | sockets bind only to 127.0.0.1 |
| Python 3.10+, SQLite, OpenSSL | no other dependency |
| Privacy | reports stay in `runtime/offchain`, only SHA-256 is stored |
| Performance | 1,000-event hash and rules audit under 1 second (measured: see report) |
| Reproducible | `bash run_all.sh` |
