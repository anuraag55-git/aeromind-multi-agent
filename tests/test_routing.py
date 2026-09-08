import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "app"))

from multi_agent_service import graph


def test_graph_has_expected_nodes():
    expected = {
        "mission_router_agent",
        "knowledge_agent",
        "vision_agent",
        "mission_agent",
        "safety_agent",
        "human",
    }
    assert expected.issubset(set(graph.nodes.keys()))


def test_active_agent_routing_skips_router():
    import drone_simulator as sim

    tid = "test-routing-session"
    sim.reset_session(tid)
    sim.set_active_agent("mission_agent", tid)
    session = sim.get_session(tid)
    assert session.active_agent == "mission_agent"
    assert session.active_agent not in ("unknown", "mission_router", "mission_router_agent")
