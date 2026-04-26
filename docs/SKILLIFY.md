# Skillify: Turning Failures into Structural Fixes

## The core distinction: latent vs deterministic

Every AI system has two modes of operation. The first is latent — the model draws on statistical patterns baked in during training to produce a plausible answer. The second is deterministic — a known, tested procedure executes and produces a verified result.

Codex CLI is powerful precisely because it can operate in both modes. The failure pattern emerges when latent reasoning fills gaps that should be covered by deterministic procedures. The model guesses at a calendar lookup, or reconstructs a filing path from memory, when a tested script already exists that does the job reliably. The guess may be right nine times out of ten. The tenth failure becomes a debugging session.

Skillify inverts this. When a failure occurs, the protocol says: do not patch the prompt. Do not add a note to a system message. Instead, build the deterministic path — the script, the test, the eval, the resolver entry — so the failure cannot recur. The skill becomes the fix.

## Why every failure becomes a skill

The standard response to an AI failure is remediation: improve the context, adjust the instruction, retry with a better prompt. This works for one-off mistakes. It does not work for structural gaps — categories of task where the model will fail repeatedly because no reliable procedure exists.

A skill is a named, tested, resolvable procedure. It has a trigger phrase so the resolver can route to it automatically. It has a deterministic script so execution does not depend on the model's latent knowledge. It has unit tests so regressions surface immediately. It has evals so routing accuracy is measured, not assumed.

The shift in mindset is this: a failure is not an anomaly to be corrected. It is evidence that a structural gap exists. Skillify gives that gap a name, a script, a test suite, and a resolver entry. The gap closes permanently.

## The 10-step checklist

Each skill must satisfy all ten checks before it is considered shipped. The `skillify doctor` command verifies the checklist automatically.

| Step | Artifact | What it enforces |
|------|----------|-----------------|
| 1 | `SKILL.md` with YAML frontmatter | Named, documented, machine-readable |
| 2 | `scripts/*.py` (deterministic) | Execution does not depend on latent reasoning |
| 3 | `tests/test_unit.py` | Unit-level correctness verified |
| 4 | `tests/test_integration.py` | Integration with real data verified |
| 5 | `evals/*.yaml` (LLM-as-judge) | Output quality measured, not assumed |
| 6 | Resolver entry in `AGENTS.md` | Codex CLI knows the skill exists |
| 7 | Skill name in `tests/test_resolver.py` | Routing accuracy is a first-class test |
| 8 | No duplicate triggers or overlapping lanes | DRY principle enforced structurally |
| 9 | `tests/test_e2e.py` | Full pipeline smoke verified |
| 10 | Brain filing via `path_for()` | Output paths never hardcoded |

The `skillify doctor` command checks all ten. Any failure is a blocking issue. A skill with seven passing checks is not a skill — it is code that happens to work today across most paths.

The checklist is not bureaucracy. Each check closes a specific failure mode. Skipping check 6 means the skill exists but Codex CLI will never route to it. Skipping check 8 means two skills can silently compete for the same intent, producing non-deterministic behavior. Skipping check 10 means output paths are fragile across machines.

Artifacts live in this repo:
- Resolver table: `AGENTS.md`
- Filing rules: `docs/FILING_RULES.md`
- Root-level resolver eval: `tests/test_resolver.py`
- Root-level audit: `tests/test_audit.py`
- E2E smoke: `tests/test_smoke.py`

## The skillify workflow: new, iterate, doctor

**Step 1: scaffold**

```bash
skillify new calendar-recall
```

This creates the ten required artifacts with stubs. The stub script fails. The stub tests fail. That is intentional — you are now in the red phase of a test-driven loop.

**Step 2: implement**

Write the deterministic script. The script must not make assumptions about the model's latent knowledge. If it needs a calendar API, it calls the calendar API. If it needs a brain lookup, it calls `path_for()`. If it needs a structured query, it executes the query.

Run `skillify test` to run unit and integration tests. Run `skillify eval` to run LLM-as-judge evals on output quality and resolver routing. These two commands are the iteration loop.

**Step 3: verify**

```bash
skillify doctor
```

All ten checks must pass. The doctor is not optional — it is the gate between "code that works on my machine" and "skill that is permanently part of the system."

If `skillify doctor` reports a DRY violation — two skills sharing a trigger phrase — the conflict must be resolved before either skill is usable. Run `skillify doctor --fix` to regenerate `AGENTS.md` from skill frontmatter, which will surface the conflict explicitly.

**Step 4: file**

If the skill writes outputs to the brain knowledge base, consult `docs/FILING_RULES.md` and use `path_for(kind, slug)` for all output paths. Never hardcode `brain/` paths in scripts.

## Why testing-as-practice matters more than testing-as-tools

The LangChain pattern — assembling chains of LLM calls with minimal scaffolding and assuming the chain is correct if it runs without error — is the latent-only mode at the framework level. It produces systems that are opaque when they fail, because there is no boundary between the part that is reliable and the part that is estimated.

Testing matters not because pytest exists but because the act of writing a test forces a specification. A test for `resolve_intent("when did I go to Singapore")` is a formal claim: given this input, the resolver must return this skill. The claim is checkable by a machine. It does not depend on reading the code carefully, reviewing a chat log, or trusting that the model interpreted the intent correctly.

When the test exists, a regression is caught in milliseconds. When the test does not exist, a regression is caught by a user filing a bug report.

The evals in `evals/*.yaml` extend this to output quality. A YAML eval file is a formal claim about what the skill's output should look like, judged by an LLM evaluator with an explicit rubric. It is still testing — the boundary between "this is what correct looks like" and "this is the code that should produce it" is explicit and machine-checkable.

The practical consequence: a skill without tests is latent. It may work. You cannot know when it stops working. A skill with tests is deterministic with respect to its test cases. You know immediately when a case breaks. The investment is small — a few dozen lines of pytest — and the return is permanent structural confidence.

## Codex CLI integration

Skills are loaded at session start via `AGENTS.md`. The resolver table maps trigger phrases to skill directories. When a user intent matches a trigger, Codex CLI loads `SKILL.md` and follows its procedure rather than relying on latent reasoning.

This is the hard rule documented in `AGENTS.md`: before answering anything that matches a trigger below, load the corresponding `skills/<name>/SKILL.md` and follow its procedure. The rule is enforced by the resolver, not by the model's self-discipline.

The `skillify resolve` command exposes the routing decision as a first-class operation:

```bash
skillify resolve "when did I go to Singapore"
# → calendar-recall
```

This makes routing testable. `tests/test_resolver.py` exercises this command across positive cases, negative cases, and edge cases including case insensitivity, whitespace, and paraphrasing.
