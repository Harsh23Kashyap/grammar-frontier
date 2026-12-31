# Grammar Frontier

An independent study related to Grammar-Aligned Decoding, with a finite exploration desk, a pinned-source checkpoint persistence diagnostic and a local checkpoint schema inspector.

[Website](https://harsh23kashyap.github.io/grammar-frontier/) · [Findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md)

The finite census contains 96 authored tasks and 3,264 scheduled records. At 32 queries, mass frontier improves average distribution alignment over sampled paths, with losses and stronger individual control cases retained. This is not a neural-model benchmark. All 1,326 capped longer runs remain identified; all required primary checkpoints exist. See findings for exact values and limits.

## Evidence and reproduction

Protocol commit `0a4c454` preceded task generation. Execution-policy commit `672ffa0` preceded the first attempt. A logging-only cap repair is documented in EXECUTION-NOTES.md. The terminal attempt 2 manifest records execution commit `b21147420c538fe61cc28c679643c2b8cc3dfd95`. The frozen first analysis, raw digest and lossless archive are retained under results/.

The finite engine, independent rational validator and analysis use the Python 3.14 standard library. Use a separate empty results/ directory for fresh execution: study/run.py refuses to replace existing raw, compressed or manifested results. Run study/validate.py and study/analyze.py after terminal collection; the analyzer refuses to overwrite first results. study/validate_analysis.py checks aggregate means and resampling. The independent validator does not import the engine and does not replay unsaved capped tails.

For the separate source diagnostic, acquire https://github.com/ebmoon/transformers-GAD at bc062c68e0d7b34e543898c9de300d62ee8d99a8 into sources/upstream. Python 3.11 and Torch 2.2.2 were used for study/checkpoint_probe.py; this is not required for finite saved-result inspection. Source SHA and fixture outcomes are in results/checkpoint-probe.json.

`python study/build_site.py` projects all 96 validated tasks and complete-primary snapshots. `node study/check_frontier.mjs` checks primary browser calculations; `node study/check_frontier_all.mjs` checks every saved checkpoint. `node study/check_checkpoint.mjs` checks source schema fixtures if present. Serve website/ with an HTTP server. No neural inference occurs in the browser.

Public-release CI verifies saved evidence/projection and browser functions; it does not retrain models or rerun the long census. Source MIT attribution is retained. Manual spoken-screen-reader, exhaustive contrast, OS reduced-motion and Lighthouse audits remain incomplete; native control/phone/recovery/export checks are recorded separately.
