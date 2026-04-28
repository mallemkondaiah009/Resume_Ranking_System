from apps.rag.bias import extract_skill_hits, sanitize_text_for_ranking


class CandidateStub:
    first_name = "Asha"
    last_name = "Rao"
    email = "asha@example.com"
    phone = "+1 555 123 4567"


def test_sanitize_text_removes_identity_and_sensitive_lines():
    text = """
    Asha Rao
    Email: asha@example.com
    Phone: +1 555 123 4567
    Date of birth: 1990-01-01
    Nationality: Example
    Django AWS leadership experience
    """

    sanitized = sanitize_text_for_ranking(text, candidate=CandidateStub())

    assert "Asha" not in sanitized
    assert "asha@example.com" not in sanitized
    assert "Date of birth" not in sanitized
    assert "Nationality" not in sanitized
    assert "Django AWS leadership experience" in sanitized


def test_extract_skill_hits_finds_required_terms():
    hits = extract_skill_hits("Built Django APIs on AWS and mentored engineers.", ["Django", "AWS", "leadership"])

    assert hits == ["AWS", "Django"]

