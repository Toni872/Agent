from core.contact import extract_contact_details


def test_extracts_and_normalizes_email_and_spanish_phone() -> None:
    details = extract_contact_details("Escríbeme a Ana@Example.com o llámame al +34 612 345 678")

    assert details.email == "ana@example.com"
    assert details.phone == "+34612345678"


def test_extracts_phone_with_international_prefix() -> None:
    details = extract_contact_details("0034 612 345 678")

    assert details.phone == "+34612345678"


def test_returns_empty_contact_details_when_none_are_present() -> None:
    assert extract_contact_details("Prefiero no compartir mis datos").email is None
    assert extract_contact_details("Prefiero no compartir mis datos").phone is None
