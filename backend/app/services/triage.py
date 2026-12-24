"""Deterministic incident triage engine.

Rule-based only. No LLM is allowed to assign authoritative severity.
Outputs are suggestions that require dispatcher review unless explicitly
verified by a human.
"""

from typing import Any

# Base severity by category (no location/urgency/corroboration considered yet)
CATEGORY_BASE_SEVERITY: dict[str, str] = {
    "FLOOD": "HIGH",
    "FIRE": "CRITICAL",
    "EARTHQUAKE": "CRITICAL",
    "LANDSLIDE": "HIGH",
    "CYCLONE": "CRITICAL",
    "MEDICAL": "MEDIUM",
    "INFRASTRUCTURE": "MEDIUM",
    "OTHER": "LOW",
}

# Keywords that raise severity when present in the description
URGENCY_KEYWORDS: dict[str, list[str]] = {
    "CRITICAL": [
        "trapped",
        "unconscious",
        "not breathing",
        "bleeding",
        "collapse",
        "explosion",
        "collapsed",
        "fire",
        "burning",
    ],
    "HIGH": [
        "injured",
        "pain",
        "rising water",
        "evacuation",
        "damage",
        "leak",
        "gas",
        "smoke",
    ],
    "MEDIUM": [
        "blocked",
        "delayed",
        "minor",
        "crack",
        "power outage",
        "outage",
    ],
}

SEVERITY_RANK: dict[str, int] = {
    "UNKNOWN": 0,
    "LOW": 1,
    "MEDIUM": 2,
    "HIGH": 3,
    "CRITICAL": 4,
}

# Explicitly reported urgency words mapped to a minimum severity
REPORTED_URGENCY_MAP: dict[str, str] = {
    "critical": "CRITICAL",
    "urgent": "HIGH",
    "emergency": "CRITICAL",
    "severe": "HIGH",
    "immediate": "HIGH",
    "serious": "HIGH",
    "low": "LOW",
    "minor": "LOW",
}

MISSING_INFO_MESSAGES: dict[str, str] = {
    "location": "Location information is missing or imprecise.",
    "description": "Description is missing or too vague to assess impact.",
    "category": "Incident category has not been specified.",
}


def _rank(severity: str) -> int:
    return SEVERITY_RANK.get(severity, 0)


def _description_boost(description: str | None) -> tuple[str, list[str]]:
    """Return (boost_severity, reasons) from description keywords."""
    if not description:
        return "UNKNOWN", []
    text = description.lower()
    best = "UNKNOWN"
    reasons: list[str] = []
    for level in ("CRITICAL", "HIGH", "MEDIUM"):
        matched = [kw for kw in URGENCY_KEYWORDS[level] if kw in text]
        if matched:
            reasons.append(f"Description contains {level} indicators: {', '.join(matched)}")
            if _rank(level) > _rank(best):
                best = level
    return best, reasons


def _reported_urgency_boost(
    reported_urgency: str | None,
) -> tuple[str, list[str]]:
    if not reported_urgency:
        return "UNKNOWN", []
    key = reported_urgency.strip().lower()
    sev = REPORTED_URGENCY_MAP.get(key)
    if sev:
        return sev, [f"Reporter indicated urgency: {reported_urgency}"]
    return "UNKNOWN", []


def triage_incident(
    category: str,
    description: str | None,
    has_location: bool,
    reported_urgency: str | None,
    corroboration_count: int = 0,
) -> dict[str, Any]:
    """Deterministically suggest a severity for an incident.

    Returns a dict with:
        suggested_severity, reasons, missing_information, confidence,
        human_review_required
    """
    reasons: list[str] = []
    missing: list[str] = []

    # 1. Base severity from category
    base_severity = CATEGORY_BASE_SEVERITY.get(category, "LOW")
    reasons.append(f"Category '{category}' base severity: {base_severity}")
    suggested = base_severity

    # 2. Description keyword boost
    desc_severity, desc_reasons = _description_boost(description)
    reasons.extend(desc_reasons)
    if _rank(desc_severity) > _rank(suggested):
        suggested = desc_severity

    # 3. Explicitly reported urgency
    rep_severity, rep_reasons = _reported_urgency_boost(reported_urgency)
    reasons.extend(rep_reasons)
    if _rank(rep_severity) > _rank(suggested):
        suggested = rep_severity

    # 4. Corroboration boost (multiple independent reports)
    if corroboration_count >= 3:
        if _rank(suggested) < _rank("CRITICAL"):
            suggested = "CRITICAL"
            reasons.append(f"{corroboration_count} corroborating reports — escalated to CRITICAL")
        reasons.append(f"{corroboration_count} corroborating reports in same area")
    elif corroboration_count == 2:
        reasons.append(f"{corroboration_count} corroborating reports in same area")

    # 5. Missing information checks
    if not has_location:
        missing.append(MISSING_INFO_MESSAGES["location"])
    if not description or len(description.strip()) < 10:
        missing.append(MISSING_INFO_MESSAGES["description"])
    if not category or category == "OTHER":
        missing.append(MISSING_INFO_MESSAGES["category"])

    # 6. Confidence calculation (deterministic)
    confidence = 0.5  # base
    if category and category != "OTHER":
        confidence += 0.15
    if description and len(description.strip()) >= 10:
        confidence += 0.15
    if has_location:
        confidence += 0.15
    if reported_urgency:
        confidence += 0.1
    if corroboration_count >= 1:
        confidence += min(0.1, 0.05 * corroboration_count)
    confidence = round(min(confidence, 0.95), 2)

    # 7. Human review requirement
    # Never auto-verify. Human review required unless high confidence + complete info
    human_review_required = True
    if confidence >= 0.8 and not missing and suggested in ("LOW", "MEDIUM"):
        human_review_required = False
    # CRITICAL and HIGH always require human review
    if suggested in ("CRITICAL", "HIGH"):
        human_review_required = True

    return {
        "suggested_severity": suggested,
        "reasons": reasons,
        "missing_information": missing,
        "confidence": confidence,
        "human_review_required": human_review_required,
    }
