# codex-skillify

> Every failure becomes a tested skill. Every skill has evals. Every eval runs daily. The bug becomes structurally impossible to repeat.

Skillify pattern for **OpenAI Codex CLI**, written in Python. Inspired by Garry Tan's GBrain. Implements all 10 steps + a `doctor` health check.

## Install

```bash
pip install -e ".[dev]"
```

## Workflow

```bash
skillify new my-skill           # 1. Scaffold SKILL.md + script + tests + evals + resolver entry
skillify test                   # 3+9. Unit + smoke tests
skillify eval                   # 5+7. LLM-as-judge + resolver routing evals
skillify doctor                 # 8. check-resolvable + DRY audit
skillify doctor --fix           # auto-repair DRY violations
skillify resolve "find my trip" # show which skill routes for an intent
```

## The 10 Steps

| Step | Artifact | Tool |
|------|----------|------|
| 1  | `SKILL.md`                          | `skillify new` |
| 2  | `scripts/*.py` (deterministic)      | `skillify new` |
| 3  | `tests/test_unit.py`                | pytest |
| 4  | `tests/test_integration.py`         | pytest -m integration |
| 5  | `evals/*.yaml` (LLM-as-judge)       | `skillify eval` |
| 6  | resolver entry in `AGENTS.md`       | `skillify new` |
| 7  | resolver eval in `tests/test_resolver.py` | `skillify eval --resolver` |
| 8  | check-resolvable + DRY audit        | `skillify doctor` |
| 9  | E2E smoke test                       | `skillify smoke` |
| 10 | brain filing rules                   | `docs/FILING_RULES.md` |

A skill that doesn't pass all ten is not a skill. It's just code that happens to work today.

## Why this exists

Codex CLI gives you tools. It does not give you an opinionated workflow for turning a failure into a permanent structural fix. This repo is that workflow.

See `docs/SKILLIFY.md` for the full philosophy.
