# Test-First Skill Authoring Protocol

For each skill:
1. Define intended behavior, trigger conditions, scope, and failure modes.
2. Write 5–10 representative and adversarial eval cases before authoring instructions.
3. Run cases without the skill; capture baseline failures.
4. Write the smallest actionable skill that addresses those failures.
5. Run the same eval suite with the skill.
6. Add regression cases for each discovered failure.
7. Review metadata, clarity, tool assumptions, and instruction conflicts.
8. Mark production-ready only after critical cases pass and a human reviews outputs.

A skill is not complete because its Markdown exists. Structural tests validate files/contracts; semantic evals validate model behavior. Report them separately.
