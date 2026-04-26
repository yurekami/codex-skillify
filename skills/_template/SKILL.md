---
name: {{NAME}}
description: "{{DESCRIPTION}}"
triggers:
  - "{{TRIGGERS}}"
lane:
  domain: {{DOMAIN}}
  scope: "{{SCOPE}}"
  source: "{{SOURCE}}"
script: scripts/{{NAME}}.py
---

# {{NAME}}

## What this skill does

{{DESCRIPTION}}

This skill provides a deterministic, scriptable answer to a class of queries that would otherwise rely on latent model reasoning. The script at `scripts/{{NAME}}.py` is the single source of truth. The agent MUST run it rather than answering from memory.

## When to use it

Use this skill when the user's intent matches one of the trigger phrases in the frontmatter above. Specifically, use it when:

- The query falls within the lane scope: `{{SCOPE}}`
- The relevant data lives in: `{{SOURCE}}`
- The domain is: `{{DOMAIN}}`

## When NOT to use it

Do NOT use this skill when:

- The query is outside the declared lane scope (check `lane.scope` above)
- A sibling skill in the same domain covers the request more precisely
- The required data is not available in `{{SOURCE}}`
- The query requires live or real-time data that the script cannot access

Check `AGENTS.md` Lane Discipline section to confirm no sibling skill has a tighter match before invoking this one.

## How to invoke the script

```bash
python scripts/{{NAME}}.py --help
```

The script is pure stdlib + pyyaml. No network calls. No side effects unless explicitly documented.

## Output contract

The script exits 0 on success, non-zero on error. On `--json`, output is newline-terminated JSON to stdout. Human-readable output goes to stdout; errors go to stderr.

## References

- Resolver entry: `AGENTS.md` (skillify:resolver section)
- Lane discipline: `AGENTS.md` (skillify:lanes section)
- Filing rules: `docs/FILING_RULES.md`
