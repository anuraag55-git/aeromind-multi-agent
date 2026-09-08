import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "app"))

import drone_simulator as sim
from drone_simulator import validate_proposed_action


def test_unsafe_low_altitude_waypoint_rejected():
    tid = "test-unsafe-wp"
    sim.reset_session(tid)
    sim.set_battery_level(85.0, tid)
    sim.current_thread.set(tid)
    validation = validate_proposed_action("set_waypoint", altitude_m=10.0)
    assert validation["approved"] is False
    assert validation.get("requires_approval") is True


def test_critical_battery_recommends_rth():
    tid = "test-unsafe-rth"
    sim.reset_session(tid)
    sim.set_battery_level(10.0, tid)
    sim.current_thread.set(tid)
    validation = validate_proposed_action("create_inspection_mission")
    assert validation["approved"] is False
    assert validation.get("recommendation") == "initiate_return_to_home"
