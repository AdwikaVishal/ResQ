from app.services.triage import triage_incident


def test_triage_severity_evaluation():
    result = triage_incident(
        category="FIRE",
        description="Building fully engulfed, people trapped inside",
        has_location=True,
        reported_urgency="critical",
        corroboration_count=0,
    )
    assert result["suggested_severity"] == "CRITICAL"
    assert result["human_review_required"] is True
    assert 0.0 <= result["confidence"] <= 1.0


def test_triage_never_auto_verifies():
    result = triage_incident(
        category="FLOOD",
        description="Minor waterlogging",
        has_location=True,
        reported_urgency="low",
        corroboration_count=0,
    )
    assert result["human_review_required"] is True


def test_triage_low_confidence_when_missing():
    result = triage_incident(
        category="OTHER",
        description=None,
        has_location=False,
        reported_urgency=None,
        corroboration_count=0,
    )
    assert result["confidence"] < 0.7
    assert len(result["missing_information"]) > 0


def test_triage_corroboration_escalates():
    base = triage_incident(category="FLOOD", description="Water on street", has_location=True, reported_urgency=None, corroboration_count=0)
    high = triage_incident(category="FLOOD", description="Water on street", has_location=True, reported_urgency=None, corroboration_count=3)
    assert high["confidence"] >= base["confidence"]
