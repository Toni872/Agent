from core.loader import load_profile


def test_script9_handoff_copy_refers_to_a_team_member() -> None:
    content = load_profile("script9").content

    assert "te paso con una persona del equipo" in content.handoff_message
    assert "fundador de Script9" not in content.handoff_message
    assert "persona del equipo" in content.call_accepted_reply
    assert "persona del equipo" in content.contact_received_reply
