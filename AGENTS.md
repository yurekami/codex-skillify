# Codex Skill Resolver

This file is the **resolver**: a routing table that maps user intents to skills. Codex CLI reads this file at session start to learn what skills exist and when to use them.

**Hard rule for the agent:** before answering anything that matches a trigger below, load the corresponding `skills/<name>/SKILL.md` and follow its procedure. Do not rely on latent reasoning when a deterministic script exists.

## Resolver Table

<!-- skillify:resolver:start -->
| Skill | Triggers (intent phrases) | Domain | Script |
|---|---|---|---|
| calendar-recall | historical calendar lookup, "find my trip", "when did I go to X", events older than 48h | calendar (past) | `skills/calendar-recall/scripts/calendar_recall.py` |
<!-- skillify:resolver:end -->

## Lane Discipline

Each domain row below documents the boundary between sibling skills. The audit (`skillify doctor`) parses this section and fails the build if two skills overlap.

<!-- skillify:lanes:start -->
### calendar
| Skill | Time domain | Source of truth |
|---|---|---|
| calendar-recall | older than 48h | local brain repo |
<!-- skillify:lanes:end -->

## Filing Rules

When a skill writes to the brain knowledge base, it must consult `docs/FILING_RULES.md` first. Skills MUST NOT hardcode output paths — call `codex_skillify.filing.path_for(kind, slug)`.

## How to add a skill

Run `skillify new <name>` to scaffold the 10 mandatory artifacts. Then run `skillify doctor` to verify nothing is dark, duplicated, or unreachable. The doctor must be green before the skill is considered shipped.
