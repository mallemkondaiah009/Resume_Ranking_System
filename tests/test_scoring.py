from decimal import Decimal

from apps.jobs.scoring import _experience_score, _missing_skills, _skill_score


def test_skill_score_handles_required_skills():
    assert _skill_score(["Django", "AWS"], ["Django"]) == 0.5
    assert _skill_score([], []) == 1.0


def test_missing_skills_is_case_insensitive():
    assert _missing_skills(["Django", "AWS"], ["django"]) == ["AWS"]


def test_experience_score_caps_at_one():
    assert _experience_score(Decimal("8"), Decimal("4")) == 1.0
    assert _experience_score(Decimal("2"), Decimal("4")) == 0.5

