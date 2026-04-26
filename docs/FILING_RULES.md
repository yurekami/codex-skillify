# Brain Filing Rules

Skills that write to the brain knowledge base must consult this document before writing any file. Use `codex_skillify.filing.path_for(kind, slug)` for all output paths. Never hardcode `brain/` paths in scripts — `skillify doctor` check 10 will fail the build.

## Filing categories

| Kind | Path | When to use | Common confusion |
|------|------|-------------|-----------------|
| `person` | `brain/persons/<slug>.md` | Information about an individual human | Do not file under `companies/` even if the person founded or leads a company |
| `company` | `brain/companies/<slug>.md` | Information about an organisation, product, or institution | If a person operates as a solo brand (e.g. a solo consultant with a branded name), file the person as primary under `persons/` and create a company alias only if the brand name is independently searched |
| `civic` | `brain/civics/<slug>.md` | Policy, government, legal analysis, regulatory context | Not for individual politicians or officials — those are people and belong under `persons/` |
| `source` | `brain/sources/<slug>.md` | Articles, papers, blog posts, primary documents you read or referenced | Not for your own writing or notes — those are originals |
| `original` | `brain/originals/<slug>.md` | Your own writing, personal notes, drafts, observations | Not for external sources you read — those are sources |

## Usage

```python
from codex_skillify.filing import path_for

# Correct usage
output_path = path_for("person", "garry-tan")
# → Path("brain/persons/garry-tan.md")

output_path = path_for("source", "ycombinator-2024-annual-report")
# → Path("brain/sources/ycombinator-2024-annual-report.md")
```

`path_for` raises `ValueError` for unknown kinds — this is intentional. If a kind is not in the table, it does not belong in the brain knowledge base without first updating this document and the filing module.

## Slug conventions

- All lowercase, hyphens only (no underscores, no spaces)
- For people: `firstname-lastname` (e.g. `garry-tan`, `sam-altman`)
- For companies: canonical name, abbreviated if long (e.g. `openai`, `y-combinator`, `anthropic`)
- For civics: jurisdiction-then-topic (e.g. `us-ai-executive-order-2023`, `eu-ai-act`)
- For sources: author-or-publication-then-topic (e.g. `altman-2024-moore-law`, `ft-2024-openai-valuation`)
- For originals: date-then-topic in ISO format (e.g. `2024-03-15-trip-notes-singapore`)

## Common misfilings

The following misfilings are common when AI agents generate paths without consulting this document. `skillify doctor` check 10 catches hardcoded paths but cannot catch wrong-kind misfilings automatically — those are a human review responsibility.

1. **Company filed under source.** An AI agent researching a company may file `openai.md` under `brain/sources/` because the company page was a source of information. Correct filing: `brain/companies/openai.md`. The source slot belongs to the document you read about the company, not the company itself.

2. **Person filed under company.** When a person is strongly associated with a company (e.g. a founder), agents sometimes file them under `brain/companies/` alongside the company. Correct: `brain/persons/garry-tan.md` for the person, `brain/companies/y-combinator.md` for the organisation.

3. **Policy filed under source.** A legislative act or regulatory document is civic content — it has ongoing relevance beyond the moment of reading. File under `brain/civics/`, not `brain/sources/`. The source slot is for documents you referenced; the civic slot is for the policy itself.

4. **Personal note filed under source.** Notes you write after reading an article belong in `brain/originals/`, not `brain/sources/`. The source slot is for the article; the original slot is for your synthesis.

5. **Solo brand filed as company only.** A consultant or creator who operates under their own name should be filed primarily as a person. Creating a company entry for the brand name without a corresponding person entry breaks cross-references and causes lookup failures.

6. **Politician filed under civic.** An individual politician, official, or public servant is a person regardless of their role. File under `brain/persons/`. The civic slot is for policies, laws, regulatory frameworks, and government programmes — not for the humans who operate them.

7. **Source filed as original.** An external article, paper, or primary document you read and want to reference belongs in `brain/sources/`, not `brain/originals/`. Originals are content you authored. Mixing these two breaks the provenance chain — you lose track of what you wrote versus what you read.

## Audit enforcement

`skillify doctor` check 10 scans every `scripts/*.py` file under `skills/` for string literals containing `brain/`. Any hardcoded path fails the build. Always use `path_for()`.
