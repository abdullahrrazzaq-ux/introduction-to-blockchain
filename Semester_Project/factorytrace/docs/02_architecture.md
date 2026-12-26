# Architecture and data model (M1, M2)

## Components and trust boundaries

```mermaid
flowchart LR
  subgraph Actors["Actor side (holds private keys)"]
    M[Manufacturer CLI]; Q[QC CLI]; L[Logistics CLI]; A[Auditor CLI, read only]
  end
  subgraph Core["Validation boundary"]
    R[Role check] --> S[OpenSSL signature check] --> N[Replay check] --> W[State machine]
  end
  M & Q & L --> R
  W --> DB[(Append-only SQLite ledger)]
  DB --> P0[Node 0] & P1[Node 1] & P2[Node 2]
  A --> DB
  D[Private QC reports, off-chain] -. SHA-256 only .-> Q
  DB -. head hash .-> X[External anchor]
```

Text version: `CLI -> role -> signature -> replay -> state machine -> SQLite ledger -> 3 peers`

## State machine

```mermaid
stateDiagram-v2
  [*] --> CREATED: BATCH_CREATED
  CREATED --> QC_APPROVED: QC_APPROVED
  CREATED --> QC_REJECTED: QC_REJECTED
  QC_APPROVED --> DISPATCHED: DISPATCHED (certificate valid)
  DISPATCHED --> RECEIVED: RECEIVED
  CREATED --> RECALLED
  QC_APPROVED --> RECALLED
  DISPATCHED --> RECALLED
  RECEIVED --> RECALLED
```

CERT_REVOKED does not move the goods. It changes the certificate status from VALID to REVOKED. After that the lot cannot be dispatched. Goods already on the road can still be recorded as received.

## Actor, key and permission matrix

| Key id | Role | Allowed events |
|---|---|---|
| MFG-A-01 | manufacturer | BATCH_CREATED, RECALLED |
| QC-A-01 | quality_officer | QC_APPROVED, QC_REJECTED, CERT_REVOKED, RECALLED |
| LOG-A-01 | logistics | DISPATCHED, RECEIVED |
| AUD-A-01 | auditor | none, read only |

Design decision: the brief does not say who may recall, so manufacturer and QC may both do it for safety.
The genesis event stores the hash of this policy, so changing a role later makes the audit fail.

## Event schema

| Field | Purpose | Signed by actor | In event hash |
|---|---|---|---|
| nonce | replay detection | yes | yes |
| batch_id, event_type, cert_id, note | business data | yes | yes |
| actor_key_id | which public key to use | yes | yes |
| document_hash | commitment to the private report | yes | yes |
| timestamp_utc | claimed time | yes | yes |
| signature | ECDSA P-256 with SHA-256, made by OpenSSL | no | yes |
| seq, event_id, prev_hash | position and link, added by the ledger | no | yes |
| event_hash | SHA-256 of all fields above | no | it is the hash |

Each event acts as one small block. Because position is not signed by the actor, removing the newest events is only visible with the external anchor.

## Network

```
        node 0
       /      \        full mesh on 127.0.0.1, UDP,
   node 1 --- node 2   acknowledgment and retry
```

## Privacy data flow

Report text -> private folder `runtime/offchain`. SHA-256 of the report -> ledger. No personal data is accepted in the samples. A plain hash of a short, guessable report could be guessed by trying many texts, so a real system should add a random salt.
