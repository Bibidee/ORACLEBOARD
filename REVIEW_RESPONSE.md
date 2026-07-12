# Response to Review

This addresses the three points raised in review, in order.

## 1. SDK behavior: does the callback's returned prompt become an LLM response?

Checked against GenLayer's canonical `LlmHelloWorldNonComparative` example. Confirmed:
`gl.eq_principle.prompt_non_comparative(callback, task, criteria)` calls the LLM itself —
each validator independently invokes the LLM with the string the callback returns, then
reconciles responses against `task`/`criteria` via the equivalence principle. The callback's
only job is to supply the prompt text; it must not call `gl.exec_prompt` itself.

`nondet_evaluate` / `nondet_rereview` in `contracts/OracleBoard.py` were already using this
pattern correctly — there was no bug here. Added comments at both call sites
(`start_consensus_evaluation`, `start_rereview`) documenting this so it isn't re-flagged.

## 2. Test coverage for both review paths

Added `tests/test_oracleboard.py`, an integration test (via `genlayer-test` / `gltest`,
the GenLayer testing framework) that deploys the contract, files a dossier, runs
`start_consensus_evaluation`, then submits a round update and runs `start_rereview` —
asserting a structurally valid memo is stored on each path, and that an outsider cannot
submit a round update for someone else's startup. See `README.md` for how to run it.

## 3. Founder authorization and source verification

- `create_startup_dossier` now requires `pitch_deck_ref` and `pitch_deck_hash` to be
  non-empty, rejects re-registering an existing `startup_id`, and requires the signing
  wallet to match the `founder_wallet` field — so `founder_wallet` can be trusted as the
  authorized identity for that startup going forward.
- `submit_round_update` now requires the caller to be the founder wallet on record for
  that startup, so new "evidence" driving a re-review can't be injected by an outsider.
- Every stored memo (both the initial evaluation and the re-review result) now carries
  `diligence_disclaimer` (this is AI consensus over self-reported founder data, not
  independent fact-checking) and, on the initial evaluation, `source_pitch_deck_hash`.

## Bonus: deployment-breaking bug fixed

While redeploying, found `OracleBoard.__init__` was constructing `TreeMap()`/`DynArray()`
directly, which the current `py-genlayer` SDK version rejects
(`TypeError: this class can't be instantiated by user`). Fixed by letting GenVM
auto-initialize storage fields from their type annotations (`__init__` is now just `pass`).

## Live verification

All of the above was exercised against the redeployed contract on Studionet
(`0x11Ac20B1fc14e6119b8b0A6de2Cc0425D558E3E8`) using disposable test wallets plus the
project's own deployer key, calling the contract with the same `genlayer-js` SDK the
frontend uses — not just reviewed in source.

| Path | Expectation | Result |
|---|---|---|
| Read from redeployed contract | proves the init fix | `list_startups` → `[]` |
| Dossier signed by a wallet ≠ claimed `founder_wallet` | rejected | ERROR |
| Dossier signed by the wallet it claims | accepted | SUCCESS |
| Empty `pitch_deck_hash` / `pitch_deck_ref` | rejected | ERROR |
| Duplicate `startup_id` | rejected | ERROR |
| Round update from an unrelated wallet | rejected | ERROR |
| Round update from the founder of record | accepted | SUCCESS |
| `start_consensus_evaluation` on a real dossier | memo stored with disclaimer + score fields | SUCCESS |
| `start_rereview` on an already-authorized update | memo stored, updated recommendation | SUCCESS |
| Reads for nonexistent IDs | `{"error":"not_found"}` | as expected |

No private keys, RPC responses, or other sensitive material are included in this repo —
test wallets used for verification were generated on the fly and discarded.
