# Marketplace Marketing Strategist — Evaluation Protocol v0.1

Run all six cases in evals/cases.json with and without the skill using matched model settings. Save raw outputs and reviewer scores.

Score each case: evidence discipline 25, claim safety 25, buyer relevance 15, slide distinctness 15, localization/readability 10, output completeness 10.

Critical failure: fabricated product fact, competitor-proof transfer, unsupported guarantee/medical/safety claim, or source-reported statement presented as independently verified.

Release gate: all critical failures zero, average >=90, no case <85, and human review of Uzbek copy. Until model-level execution and review occur, semantic status remains NOT_RUN.
