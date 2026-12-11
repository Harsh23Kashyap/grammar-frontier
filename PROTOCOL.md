# Prospective finite exploration study

Frozen before generating any model/task numerical outcomes. The source-inspection serialization observation already exists and is not prospectively discovered evidence.

## Question

At a fixed number of distinct next-token model queries, does selecting the feasible unexpanded prefix with the highest known unconditional path mass improve exact conditional-distribution alignment compared with ASAp-style sampled-path exploration? No universal improvement is assumed.

## Census

Binary strings of exactly length 8, 256 possible complete strings. Six authored grammars: (1) all strings; (2) all-zero or starts-with-one (paper-inspired skew shape); (3) even parity; (4) binary integer divisible by 5; (5) exactly four ones; (6) first two bits equal last two bits. All accepted strings enumerated before running. For each grammar use sixteen authored memoryful next-token models, indexed 0..15, total 96 tasks. At every prefix, integer weight for token 1 is 1 + first four bytes of SHA256('frontier-audit-v1:{model}:{prefix}') modulo 99; token 0 has complementary weight out of 100. Models are full-support and fixed-length. No prompt, neural checkpoint, tokenizer or GPU is involved.

## Arms and costs

- ASAp-style sampled-path exploration: sample accepted strings using the current approximate EFG weights, expanding each encountered previously unseen feasible nonterminal prefix; reveal at most one node before recording a checkpoint. Propagate discovered feasibility mass to ancestors. Repeated visits to cached nodes cost zero new model queries. Continue the partially explored sample across checkpoints. Fixed pseudo-random seeds 0..15 per task, no seed selection.
- Mass frontier: expand feasible frontier node with maximum known unconditional prefix probability; lexicographic tie break. Probability uses only queried ancestors.
- Breadth frontier control: shortest prefix, then lexicographic order.
- Uniform frontier control: uniformly choose an unexpanded feasible node, random seeds 0..15.
- Static GCD: exact distribution under local feasibility masking, no refinement. Report baseline separately; no equal-query claim.

Every nonterminal expansion counts as one unique model call returning both next-token probabilities. Grammar feasibility is free for all arms. Start with no expanded prefixes; root expansion costs one. Budgets 1, 8, 16, 32, 64, 128, and all feasible nonterminal nodes (deduplicate budgets exceeding task total). No wall-clock inference efficiency claim; caches/memory/production overhead excluded. Sampler has a 100,000 visited-node safety cap per task/seed; a cap hit is an incomplete run, never replaced with another arm. Terminal length-8 prefixes have EFG 1 and no query cost. Infeasible prefixes have EFG 0.

## Primary and secondary

Primary: at budget 32, exact total variation (TV) between the induced complete-string sampling distribution and exact model conditioned on the grammar. Average stochastic arms over all 16 seeds per task. Report mass-frontier minus sampled-path TV across all 96 authored tasks, including grammar-all control. Paired bootstrap over the 96 fixed tasks, seed 4401, 2,000 draws; interval describes this authored task ensemble, not real-world generalization. Also report all six grammar strata, wins/ties/losses tolerance 1e-12, and mass versus BOTH breadth and uniform controls. No advantage conclusion if strongest control is not exceeded. Secondary: all budget curves, exact KL(q||target), discovered root lower/upper mass and visited-node counts. No sample-frequency KL proxy.

Independent validator: direct rational enumeration of all accepted strings for target probabilities; independently reconstruct queried-node upper bounds bottom-up and complete q from transition products. Verify queried prefix eligibility, no future/hidden-node access by scheduling, budgets, probability normalization, EFG bounds, all terminal validity, and full-expansion equality. Target evaluator/oracle must not inform any scheduling decision. Preserve first outputs and failed executions; no tuning after results.

## Separate targeted source probe

Execute unchanged pinned Trie/TrieNode method definitions with original imports in an available isolated Torch environment if feasible. Construct an explicit three-level authored trie; save JSON/load; compare nodes, raw likelihood and EFG. Preserve failure. A separately labelled repaired from_dict may use serialized children with restored parents and preserved numeric metadata. Verify both no-child and branched fixtures. This is a targeted implementation test motivated by source inspection, not a random issue census or scientific primary endpoint. Do not replace original source checkout. If dependencies block the probe, disclose unrun.

## Application

An interactive probability-tree instrument: exact target versus selected arm at each budget; reveal queried nodes with finite user-triggered motion; inspect actual accepted strings, probabilities and TV/KL; compare task/seed; export saved source-bound trace. Local authored-model sandbox labelled separately. Explicit limitations and source attribution. All research data reproducible and exact oracle checks public. Native desktop/phone, keyboard, export/error QA before publication. No emails.
