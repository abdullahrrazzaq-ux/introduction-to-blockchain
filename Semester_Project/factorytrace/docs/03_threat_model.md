# Threat register and adversarial tests (M3)

| # | Threat | Attack tried | Result | Test | What remains |
|---|---|---|---|---|---|
| T1 | Tampering | edit a stored event | digest mismatch | AT-06 | none if audit is run |
| T2 | Broken link | change prev_hash and re-hash that event | broken link | AT-06b | none if audit is run |
| T3 | Full re-hash without keys | edit event, recompute every hash | signature invalid | `test_rehashed_forgery_fails_on_signature` | stolen keys |
| T4 | Replay | send an accepted signed request again | nonce refused | AT-07 | none inside one ledger |
| T5 | Forgery | sign a QC request with the logistics key | signature invalid | `test_wrong_private_key` | stolen keys |
| T6 | Payload change after signing | change certificate id | signature invalid | AT-08 | none |
| T7 | Privilege abuse | logistics approves a lot | role refused | AT-03 | a dishonest QC officer |
| T8 | Role change | edit the policy file | policy differs from genesis | `test_swapped_policy_detected` | attacker who rebuilds everything from genesis |
| T9 | Reordering | swap two events and re-hash | workflow violation | `test_reordering_detected` | swaps between unrelated lots need the anchor |
| T10 | Truncation | cut the newest events | **not detected** by the chain, detected with the anchor | `test_truncation_needs_external_anchor` | anchor must be stored safely |
| T11 | Direct SQL edit | UPDATE or DELETE | blocked by trigger | `test_database_blocks_update_and_delete` | file owner can drop the trigger, then T1 or T10 applies |

The most important honest finding is T10. Hashes and signatures show that the remaining events are real. They do not show that no event is missing.

Mitigations for real use: hardware-protected keys, key rotation, independent nodes run by different companies, and regular publication of the head hash.
