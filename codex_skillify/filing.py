"""Brain filing rules: path_for(kind, slug) -> Path."""
from pathlib import Path

_KIND_MAP = {
    "person": "persons",
    "company": "companies",
    "civic": "civics",
    "source": "sources",
    "original": "originals",
}


def path_for(kind: str, slug: str) -> Path:
    """Return the canonical brain path for a knowledge-base entry.

    Args:
        kind: One of 'person', 'company', 'civic', 'source', 'original'.
        slug: Filename slug (without .md extension).

    Returns:
        Path like ``brain/persons/john-doe.md``.

    Raises:
        ValueError: If *kind* is not recognised.
    """
    if kind not in _KIND_MAP:
        raise ValueError(
            f"Unknown kind {kind!r}. Valid kinds: {list(_KIND_MAP)}"
        )
    return Path("brain") / _KIND_MAP[kind] / f"{slug}.md"
