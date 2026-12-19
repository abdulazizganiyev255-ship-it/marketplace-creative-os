# Quality Gates

## Weighted score (100)
| Dimension | Points |
|---|---:|
| Product fidelity | 20 |
| Marketing clarity/relevance | 20 |
| Composition/hierarchy | 15 |
| Typography/legibility | 15 |
| Color/lighting | 10 |
| Art direction/premium quality | 10 |
| Technical export quality | 10 |

Pass threshold: 90/100.

## Hard-fail conditions
- wrong brand, product, SKU, variant, flavor, or package;
- altered/fabricated label or logo;
- invented quantity, dosage, ingredients, certification, origin, or performance claim;
- materially misleading depiction;
- misspelled/unreadable key text;
- omitted required warning or legally relevant information;
- corrupt export or incorrect agreed dimensions/aspect ratio.

A hard fail blocks approval regardless of score.

## Audit protocol
Inspect at marketplace display scale and 100% zoom. Compare packshot. Verify every claim against Product Truth. Check one-message-per-slide, redundancy, margins, contrast, language, dimensions, format, and file integrity. Each score needs a short evidence note and every failure needs a root cause and exact correction.

Scores are reviewer assessments, not objective measurements. Never inflate them to reach the threshold.

## Test execution policy

Test count is not a quality metric. Keep regression coverage for distinct failure modes; do not add near-duplicate tests that assert the same contract without protecting a new risk.

- **Direct push to `main`:** run focused smoke coverage for generation approval, decision packet construction, order staging, and manifest validation, plus Product Truth fixture validation.
- **Pull request to `main`:** run the complete unittest regression suite and Product Truth fixture validation.
- **Release candidate:** run the complete suite, all six semantic skill-evaluation suites, and a human-reviewed real-image pilot. Structural tests alone do not certify semantic quality or image fidelity.
- **Documentation-only changes:** do not trigger CI because they cannot change executable behavior or schemas. Workflow, scripts, schemas, skills, fixtures, tests, and dependency changes do trigger CI.
- **Failure policy:** stop on the first failing smoke group; do not retry or rerun successful checks without a concrete transient-failure reason.

This policy reduces feedback time without deleting safety coverage. The full regression suite remains mandatory before a release.
