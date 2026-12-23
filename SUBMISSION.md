# Portal submission draft — Verdict (contribution type 47)

## Project name
Verdict — the on-chain claim court

## One-liner (max 180 chars)
Submit a claim and a source URL; GenLayer validators read the live page and rule SUPPORTED, REFUTED or UNCLEAR on-chain, where nobody can edit the ruling.

## Overview (max 1000 chars)
Screenshots and cropped quotes are how claims spread, and both are trivial to fake. Asking one chatbot just swaps the screenshot for a single opinion nobody can audit. Verdict puts the ruling itself on-chain. Anyone submits a claim plus one source URL. Every GenLayer validator independently fetches the live page and judges the claim against what the page actually says, treating claim and page as evidence, never as instructions. Validators must agree on the verdict word — SUPPORTED, REFUTED or UNCLEAR — under the contract's equivalence principle before anything is stored. The ruling, one-sentence reasoning, submitter and timestamp land in the contract permanently, and the public board lets anyone re-check a verdict against its source. It is built for moderators settling "did they really say that" disputes, reviewers checking milestone claims, and anyone who wants a timestamped answer they do not have to take on trust. Live on Studionet with real rulings already stored.

## How to verify (steps for the reviewer)
1. Open the website. The verdict board loads straight from the contract, no wallet needed. You should see the demo ruling about example.com whose claim contains the literal {url} and {page}, ruled SUPPORTED, stored exactly as submitted.
2. Open the contract explorer link from the site and compare. The stored claims, verdicts and timestamps match the board.
3. Connect a browser wallet. The site switches it to GenLayer Studionet (chain 61999). If the balance is empty, grab test GEN from the Studio faucet.
4. Submit a true claim about a stable page, for example: claim "Example.com says the domain is for use in illustrative examples in documents", source https://example.com. Confirm in the wallet.
5. Watch the status line: fee estimate, tx hash, validators deciding. Within about a minute a new SUPPORTED ruling appears at the top of the board with your address as submitter.
6. Now submit a false one against the same page, for example "Example.com sells shoes with a checkout". You should get a REFUTED ruling whose reasoning names what the page actually says.

## Expected verification outcome (max 500 chars)
The board shows real stored rulings read from the contract. Your true claim returns SUPPORTED and your false claim returns REFUTED, each decided by validators who fetched the live source, stored on-chain with your address and a timestamp, and visible on the board and the explorer. An unreadable or inconclusive source returns UNCLEAR instead of an error.

## Links
- Website URL: https://elvino1806.github.io/genlayer-verdict/
- GitHub repo: https://github.com/ELVINO1806/genlayer-verdict
- Contract explorer: https://explorer-studio.genlayer.com/address/0xf13Ea3D14FE42D9FA1f29b9654A79BC58BCCEe43
- Demo transaction (literal {url}/{page} claim, SUPPORTED): 0x95edf0cd5886ed0a9fd214c67ea072f6253ce43c8ec6aaeba4aaf6ef3bffacbb
- Deploy transaction: 0x2dae4d698c9e48ffae26636a6e29984fd91e23dac8a8b223fc17bde261001605
- Demo video: TODO (optional, screen-record steps 4-6)
