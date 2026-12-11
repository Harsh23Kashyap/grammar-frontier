# Grammar-frontier exploration and checkpoint persistence

The full 21-page Grammar-Aligned Decoding paper and selected official source files were read before the prospective finite study. This project combines a source-bound persistence diagnostic and a separate authored finite-model experiment. Neither is a neural generation benchmark.

## Registered finite result

Across 96 fixed authored tasks, probability-mass frontier exploration reduced exact total variation from the grammar-conditioned target by 0.01400575 on average relative to sampled-path exploration at32 distinct next-token queries. The registered fixed-task bootstrap interval was [-0.02006067,-0.00838192]. Mass frontier won55tasks, tied20 and lost21, using tolerance1e-12.

Mean differences against breadth and uniform-frontier controls were -0.0232030 and -0.0416920 respectively. These averages do not establish universal dominance. In the mod5 grammar, breadth and uniform had smaller mean errors than mass frontier; individual cases elsewhere also favored a control. The unconstrained grammar supplies16 no-op controls where conditioning does not change the distribution.

The models are explicit hash-defined, memoryful binary next-token distributions over length-eight words. Six grammars and sixteen models were fixed before execution. There is no neural checkpoint, tokenizer, prompt or GPU. The experiment tests finite query allocation rather than task correctness, semantic quality or wall-clock inference efficiency. Every model query returns both next-token probabilities; grammar feasibility checks and cached visits have zero query cost by design.

## Incomplete runs and complete primary

The attempt2 census contains3,264 scheduled rows and24,714 saved checkpoints including baselines. 1,326 sampled-path runs hit the registered100,000visited-node cap before complete expansion. They remain incomplete. All required budget32 checkpoints are present for all16 stochastic seeds in all96tasks, so the registered primary comparison is complete. Later missing checkpoints are not imputed or averaged over fewer seeds.

The original first execution stopped at its first safety-cap exception after two deterministic rows. It failed to serialize available partial checkpoints. A logging-only repair retained capped rows in a separate attempt2 file without changing models, policies, caps, seeds or budgets; the original two-row file and failed log remain. See EXECUTION-NOTES.md. The successful collection took about3,849seconds on the local CPU; that elapsed time is not a model-inference efficiency benchmark.

## Independent checks

An independent rational-enumeration validator checked targets, distributions, TV/KL, root upper/lower bounds and query order through each last saved checkpoint for all3,264runs. It does not import the exploration engine. All complete full expansions equal the exact target. Unsaved tails after a capped run's final checkpoint were not independently replayed; only cap metadata is checked there. All96primary task means and the registered bootstrap were reaggregated separately.

The actual browser finite evaluator also matches all24,714 independently validated saved checkpoints within2e-12. The original87,222,015-byte execution has SHA256544fefc058086fbdf23e16339e11f7dae1f265114c89f877962f0d524c166774. Its10,712,826-byte gzip archive has a verified lossless round trip. The original uncompressed file is kept locally; archive loading verifies the original digest before analysis. No scientific rerun or tuning followed the outcomes.

## Source persistence diagnostic

Selected unchanged official Trie/TrieNode code, commit bc062c68e0d7b34e543898c9de300d62ee8d99a8, was executed with Torch2.2.2 on five authored fixtures. Four nonempty trees lose children when reloaded; the empty control round-trips. The source deserializer iterates the freshly initialized empty child collection instead of the serialized entries. A separate repair reconstructs children and parent links, preserving all stored metadata and path likelihoods for all five fixtures. This is not a prevalence estimate or evidence of neural-generation quality changes.

## Applications

The exploration desk compares recorded strategies, exposes missing later-budget evidence, replays query orders with bounded manual/timed controls, and lets visitors choose their own prefixes in an explicitly labeled authored-model calculation. It exports full distributions and exact query provenance. Local intermediate replay calculations are not represented as additional observed experimental checkpoints.

The checkpoint desk compares saved/original/repaired trees. The local JSON inspector checks schema, finite numerical fields, duplicate children and limits without uploading input. A structurally valid tree is not a certificate that its model probabilities or calibration are correct. These applications extend the work into inspectable tools without changing the original scientific claims.
