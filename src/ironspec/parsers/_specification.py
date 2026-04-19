"""Feature boundary extraction from specification.md."""

from __future__ import annotations

import re

from ironspec.models.warnings import AcceptanceCriterion

# Known subsection names that are NOT feature headings
_KNOWN_SUBSECTIONS = frozenset({
    "background",
    "acceptance criteria",
    "in scope",
    "out of scope",
    "overview",
    "introduction",
    "context",
})

# Primary regex: ## Feature N: Title or ## N. Title
_NUMBERED_FEATURE_RE = re.compile(
    r"^##\s+(?:Feature\s+)?(\d+)[.:]\s*(.+)$",
    re.MULTILINE,
)


def extract_preamble(feature_body: str) -> str:
    """Extract the preamble (background) text from a feature body.

    Returns only the text before the first ### subsection. If the first
    paragraph before any subsection is the only preamble content, returns
    that paragraph (which matches the goal). This ensures that when the
    preamble equals the goal, no ### Background section is emitted,
    keeping the parse -> emit -> re-parse context field stable.

    Args:
        feature_body: Full body text of a feature section.

    Returns:
        Text before the first ### heading, stripped.
    """
    # Find the first ### subsection
    h3_match = re.search(r"^###\s+", feature_body, re.MULTILINE)
    if h3_match:
        return feature_body[: h3_match.start()].strip()
    return feature_body.strip()


def extract_features(body: str) -> list[dict]:
    """Extract feature sections from specification.md body.

    Returns list of {"number": str, "title": str, "body": str} dicts.

    Primary: matches ## Feature N: Title or ## N. Title headings.
    Fallback: any h2 that is not a known subsection header, auto-numbered.
    Fallback features include a speckit.feature_boundary_heuristic parse_warning
    flag in their dict (callers should emit the warning).
    """
    features: list[dict] = []

    # Split on h2 boundaries to get body slices
    h2_pattern = re.compile(r"^(##\s+.+)$", re.MULTILINE)
    positions = [(m.start(), m.group(0)) for m in h2_pattern.finditer(body)]

    # Attempt primary extraction
    primary_matches = list(_NUMBERED_FEATURE_RE.finditer(body))

    if primary_matches:
        for m in primary_matches:
            num = m.group(1)
            title = m.group(2).strip()
            start = m.end()
            # Find next h2 or end
            next_h2 = next(
                (pos for pos, _ in positions if pos > m.start()), len(body)
            )
            # Advance past any newline at m.end()
            feature_body = body[start:next_h2].strip()
            features.append({
                "number": num,
                "title": title,
                "body": feature_body,
                "heuristic": False,
            })
        return features

    # Fallback: any h2 not in known subsections
    auto_num = 0
    for pos, heading_text in positions:
        title_raw = re.sub(r"^##\s+", "", heading_text).strip()
        if title_raw.lower() in _KNOWN_SUBSECTIONS:
            continue
        # Skip numbered headings handled by primary (shouldn't occur here)
        auto_num += 1
        # Find next h2 or end
        next_h2 = next((p for p, _ in positions if p > pos), len(body))
        heading_end = body.index("\n", pos) + 1 if "\n" in body[pos:] else len(body)
        feature_body = body[heading_end:next_h2].strip()
        features.append({
            "number": str(auto_num),
            "title": title_raw,
            "body": feature_body,
            "heuristic": True,
        })

    return features


def extract_acceptance_criteria(feature_body: str) -> list[AcceptanceCriterion]:
    """Extract acceptance criteria from a feature section body.

    Looks for ### Acceptance Criteria subsection and extracts
    - [ ] and - [x] checkbox items as AcceptanceCriterion instances.
    """
    criteria: list[AcceptanceCriterion] = []

    # Find ### Acceptance Criteria section
    ac_match = re.search(
        r"###\s+Acceptance Criteria\s*\n(.*?)(?=\n###\s|\n##\s|\Z)",
        feature_body,
        re.DOTALL,
    )
    if not ac_match:
        return criteria

    section_text = ac_match.group(1)
    # Extract checkbox items
    for line in section_text.split("\n"):
        stripped = line.strip()
        cb_match = re.match(r"^-\s+\[[ xX]\]\s+(.+)$", stripped)
        if cb_match:
            text = cb_match.group(1).strip()
            criteria.append(AcceptanceCriterion(description=text, verifiable=True))

    return criteria


def extract_scope(feature_body: str, section: str) -> list[str]:
    """Extract items from a ### In Scope or ### Out of Scope subsection.

    Args:
        feature_body: Body text of a single feature section.
        section: Section name to look for (e.g. "In Scope" or "Out of Scope").

    Returns:
        List of bullet-item strings from the section.
    """
    items: list[str] = []

    pattern = re.compile(
        rf"###\s+{re.escape(section)}\s*\n(.*?)(?=\n###\s|\n##\s|\n---\s*\n|\Z)",
        re.DOTALL,
    )
    match = pattern.search(feature_body)
    if not match:
        return items

    for line in match.group(1).split("\n"):
        stripped = line.strip()
        if stripped.startswith("-"):
            item = re.sub(r"^-\s*", "", stripped).strip()
            if item:
                items.append(item)

    return items
