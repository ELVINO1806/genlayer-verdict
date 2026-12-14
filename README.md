# Verdict — the on-chain claim court

Submit a claim and a source URL. GenLayer validators fetch the live page,
judge the claim against what the page actually says, and store the ruling
on-chain where nobody can edit it afterwards.

**Live app:** https://elvino1806.github.io/genlayer-verdict/
**Source:** https://github.com/ELVINO1806/genlayer-verdict

**Live contract (GenLayer Studionet, chain 61999):**
`0xcf3a6A24D65B69112b0E12DEc2F9f39A56892000`
Explorer: https://explorer-studio.genlayer.com/address/0xcf3a6A24D65B69112b0E12DEc2F9f39A56892000

## The trust problem

Claims travel as screenshots, cropped quotes and "trust me" posts. All three
are trivial to fake, and by the time anyone checks, the source has moved or
the post is deleted. The usual fix — ask one AI chatbot — just swaps the
screenshot for a single model's opinion that nobody can audit or reproduce.

Verdict moves the ruling itself on-chain. The claim and source are recorded
exactly as submitted. Every validator independently reads the live source and
rules SUPPORTED, REFUTED or UNCLEAR. They must agree on the verdict word
under the contract's equivalence principle before anything is stored. The
result is a public board of rulings that any third party can re-check against
the same source, with the submitter and timestamp attached.

Who would keep using it: community moderators settling "did they really say
that" disputes, bounty and grant reviewers checking milestone claims against
a public page, and anyone who wants a timestamped, tamper-proof answer to
"does this source back this claim" without trusting one screenshot or one
chatbot.

## How it works

1. A user calls `submit_claim(claim, source_url)` from the frontend.
2. Inside the contract, each validator runs the same non-deterministic step:
   `gl.nondet.web.render(url, mode="text")` fetches the live page, then
   `gl.nondet.exec_prompt(...)` judges the claim from that text only. The
   prompt treats claim and page as evidence, never as instructions, which
   blunts prompt injection from either side.
3. `gl.eq_principle.prompt_comparative` compares the validators' rulings.
   Equivalent means the same verdict word before the pipe; the one-sentence
   reasoning may be worded differently.
4. The contract stores `{id, claim, source_url, submitter, verdict,
   reasoning, submitted_at}` as JSON in a `DynArray[str]` and returns the id.
   An unreadable page rules UNCLEAR instead of failing the transaction.
5. `count()`, `get_claim(id)` and `get_recent(n)` are public views. The
   frontend board reads `get_recent(20)` with no wallet needed.

Limits are deliberate: claims 8–500 chars, URLs http(s) up to 500 chars, page
text truncated to 6,000 chars, reasoning capped at 240 chars. One claim, one
source, one ruling — small enough that validators genuinely re-derive it.

## Proof it runs

Deployed 14 Dec 2026 on Studionet. Deploy tx
`0x5eae83dea5d44fdc3c7528be1edf51d475b3fbae6e0734c304e779a9b389f0ff`.

Two real claims already ruled and stored:

- Claim #0 — "Example.com says the domain is for use in illustrative examples
  in documents" (https://example.com) → **SUPPORTED**, tx
  `0xae4ad70a37e0c142412aefb4c7cd07083470d4f3a6beaac73a0f03ef034ffaf6`
- Claim #1 — "Example.com is an online shoe store with prices and a checkout"
  (https://example.com) → **REFUTED**, tx
  `0xc9d6efc6ee68fa471f3b9dd10ce9d04d8088763f969939c070cc4a36bbdd62d3`

`deployment.json` records the addresses and the stored board state.

## Run it

Frontend: one static file, no build step.

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

It loads `genlayer-js` 2.2.0 from a CDN, reads the board from Studionet RPC
(`https://studio.genlayer.com/api`), and for submissions connects an
EIP-1193 wallet, switches it to chain 61999, estimates fees with
`estimateTransactionFeesForWrite`, sends `submit_claim`, waits for the
decision, then refreshes the board. Test GEN comes from the Studio faucet.

Contract tooling (Python, `genlayer-py`):

```bash
python3 scripts/run.py deploy                 # deploy contracts/verdict.py
python3 scripts/run.py claim "<claim>" "<url>"  # submit one claim, wait for decision
python3 scripts/run.py read                   # print count + recent verdicts
```

The script reads the deployer key from `~/.genlayer/wallet.json`, funds the
account through the Studio `sim_fundAccount` RPC when the balance is low, and
always passes estimated fees — writes without a fee distribution revert on
Studio. State lands in `deployment.json`.

## Verify it yourself (steward path)

1. Open the website and read the verdict board. No wallet needed. Expected:
   at least the two example.com rulings above, SUPPORTED and REFUTED.
2. Open the contract on the explorer link above and compare the stored
   claims with the board. Expected: same claims, verdicts and timestamps.
3. Connect a browser wallet, let the site switch it to Studionet (61999),
   get test GEN from the Studio faucet if the balance is empty.
4. Submit a claim you know is true about a stable page, for example claim
   "Example.com says the domain is for use in illustrative examples in
   documents" with source `https://example.com`. Expected: the wallet asks
   to confirm, the status line shows the tx hash, validators decide within
   about a minute, and a new SUPPORTED ruling appears at the top of the
   board with your address as submitter.
5. Submit a false one against the same page, for example "Example.com sells
   shoes with a checkout". Expected: a REFUTED ruling with reasoning naming
   what the page actually says.

## Honest limits

- One source per claim. A claim needing two pages to settle will often rule
  UNCLEAR, by design.
- The ruling is only as good as the page at fetch time. Verdict records when
  it was judged, not a snapshot of the page.
- Studionet is a test network. The same contract is the production artifact;
  moving networks is a redeploy, not a rewrite.
