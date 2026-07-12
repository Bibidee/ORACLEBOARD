# OracleBoard

**Decentralized Startup Investment Committee on GenLayer**

OracleBoard is a decentralized startup investment committee built on GenLayer. Founders submit a structured dossier — metrics, market thesis, roadmap, risks, and funding ask — directly to a GenLayer Intelligent Contract. Multiple AI validator nodes independently evaluate the dossier, reach consensus through GenLayer's equivocation principle, and produce a signed investment memo stored on-chain.

The memo includes an investment recommendation (STRONG INVEST to HIGH RISK PASS), numeric scores across six dimensions (market, founder, execution, traction, business model, defensibility), written assessments, risk flags, and re-review conditions. No single party controls the verdict.

If the committee issues a cautious recommendation, founders can submit new evidence — updated metrics, new partnerships, responses to red flags — and trigger a re-review. GenLayer validators re-evaluate the original dossier against the new information and issue an updated consensus memo.

Every action — dossier submission, consensus evaluation, round update, re-review — is a signed on-chain transaction. The full investment trail is transparent, auditable, and appealable. OracleBoard replaces opaque investment gatekeeping with verifiable, consensus-backed startup judgement.

---

## Stack

- **Frontend** — Next.js 15, Tailwind CSS v4, TypeScript
- **Contract** — GenLayer Intelligent Contract (Python)
- **Chain** — GenLayer Studionet (Chain ID 61999)
- **SDK** — genlayer-js

---

## Contract

```
0x11Ac20B1fc14e6119b8b0A6de2Cc0425D558E3E8
```

[View on GenLayer Explorer](https://explorer-studio.genlayer.com/address/0x11Ac20B1fc14e6119b8b0A6de2Cc0425D558E3E8)

---

## Pages

| Route | Description |
|---|---|
| `/overview` | Live investment pipeline dashboard |
| `/startups/new` | Submit a startup dossier |
| `/startups/[startupId]` | Full startup profile with 6 tabs |
| `/startups/[startupId]/rereview` | Submit round update and trigger re-review |

---

## Startup Profile Tabs

- **Dossier** — raw submitted data
- **Due Diligence Room** — structured diligence material validators evaluated
- **Consensus Memo** — AI-generated investment memo from GenLayer consensus
- **Score Dashboard** — numeric scores across 6 investment dimensions
- **Round Updates** — new evidence submissions and re-review requests
- **Transaction Trail** — full on-chain history with explorer links

---

## Flow

```
Submit Dossier
    ↓
Start Consensus Evaluation  (GenLayer validators reach consensus)
    ↓
Investment Memo Issued  (recommendation + scores + written assessments)
    ↓
Submit Round Update  (new evidence, updated metrics, red flag responses)
    ↓
Start Re-review  (validators re-evaluate against new information)
    ↓
Updated Memo Issued
```

---

## Running Locally

```bash
npm install
npm run dev
```

Create `.env.local`:

```
NEXT_PUBLIC_GENLAYER_RPC_URL=https://studio.genlayer.com/api
NEXT_PUBLIC_GENLAYER_CHAIN_ID=61999
NEXT_PUBLIC_CONTRACT_ADDRESS=0x11Ac20B1fc14e6119b8b0A6de2Cc0425D558E3E8
```

Connect MetaMask to GenLayer Studionet (Chain ID 61999) to submit transactions.

---

## Testing the Contract

`tests/test_oracleboard.py` is an integration test suite (via `genlayer-test`)
that exercises both consensus-evaluation code paths — the initial dossier
review and the founder-submitted round-update re-review — end to end against
a running GenLayer node, and asserts a structurally valid memo is stored for
each. It also asserts that only the founder wallet on record for a startup
can submit round updates.

```bash
pip install -r requirements-test.txt
gltest tests/test_oracleboard.py
```

Requires a running localnet/studio node (with an LLM provider configured) —
see [Development Setup](https://docs.genlayer.com/developers/intelligent-contracts/tooling-setup).
