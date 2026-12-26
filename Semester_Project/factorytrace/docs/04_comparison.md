# Design comparison (weeks 6, 11, 14)

## Bitcoin and Ethereum

| Point | Bitcoin (UTXO) | Ethereum (accounts) | FactoryTrace |
|---|---|---|---|
| State | set of unspent outputs | balance, nonce, contract storage per account | current state per batch, rebuilt from events |
| Change | spend old outputs, create new ones | transaction changes stored state | event moves the batch to its next state |
| Replay protection | an output can be spent once | account nonce | unique nonce per request |
| Rules | limited script | general smart contracts | fixed Python state machine |
| Agreement | Proof of Work | Proof of Stake | none, one ledger writer |

A batch is closer to the Ethereum model, because it is an object with a changing state and rules about who may change it. The UTXO model fits value that is split and joined. It could be useful if one lot were divided into many smaller lots.

**Platform choice:** if several independent companies really had to share control, a permissioned framework would fit better than a public chain, since members are known, the data is private and fees are not wanted.

## Proof of Work and Proof of Stake (toy models)

| Point | PoW model | PoS model |
|---|---|---|
| How the proposer is chosen | first to find a hash with leading zeros | random draw weighted by stake |
| Work per slot | about 16 times more attempts for each extra zero | one random draw |
| Penalty for cheating | wasted computing | stake is reduced (slashing) |
| Missing in my model | network, difficulty adjustment, rewards | signatures, voting, finality, secure randomness |

Measured values are in `evidence/consensus.csv`.

## Shared ledger or normal signed database?

| Question | Signed central database | Shared ledger |
|---|---|---|
| One trusted owner? | best choice: simple, fast, cheap | extra complexity for little value |
| Several companies that do not trust one operator? | the operator can hide or cut records | each member keeps and checks its own copy |
| Correcting mistakes | easy, needs an audit log | new correcting event only |
| Running cost | low | several nodes, key management, governance |

**My conclusion:** for one factory, a normal database with signed records and an external head hash is enough. A shared ledger becomes reasonable only when suppliers, factory, transporter and customer all need equal control.
