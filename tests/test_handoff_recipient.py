from core.agent import AgentReply, ConversationEngine
from core.loader import load_profile
from core.session import InMemorySessionStore


async def _reply(profile_name: str, message: str) -> AgentReply:
    profile = load_profile(profile_name)
    engine = ConversationEngine(profile, store=InMemorySessionStore())
    return await engine.handle("handoff", message)


async def test_handoff_to_profile_recipient_by_name() -> None:
    # Script9 deriva a Antonio.
    script9 = await _reply("script9", "Quiero hablar con Antonio")
    assert script9.escalated is True
    assert script9.guard == "human_requested"

    # Demo deriva a Sara; el nombre viene del perfil, no está hardcodeado en el core.
    demo = await _reply("demo", "Necesito hablar con Sara")
    assert demo.escalated is True
    assert demo.guard == "human_requested"
