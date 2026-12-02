# Hakili
## Goal
Establish an independent Y7 Labs research repository and measure Soma on a small documented corpus.
## Non-goals
Initial scope excludes training infrastructure and product integration.
## Users
Y7 Labs researchers studying documents in Burkina Faso.
## Core flows
1. Acquire and verify samples, start a separate runtime, run inference, and evaluate raw outputs in scripts and notebooks.
## Acceptance criteria
- [ ] Corpus provenance and image integrity are recorded. verify: validate the manifest and image hashes.
- [ ] The same pinned model and prompts can be served for a baseline. verify: check runtime health and generate image responses.
- [ ] Results distinguish output failures and cache states. verify: unit tests and recorded baseline outputs.
- [ ] Inspection and evaluation notebooks are usable. verify: execute notebooks against saved evidence.
## Risks and assumptions
Docker access and authentic local corpus permissions may constrain the first run.
## Decision log
Use Docker Model Runner when available, with isolated llama.cpp as the portable fallback and native llama.cpp for immediate measurement. Compare backends using the same model and prompts.
## Open questions
Which local collections can provide handwriting, degradation and mixed layout with documented rights?
