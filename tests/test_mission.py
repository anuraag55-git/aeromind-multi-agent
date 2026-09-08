import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "app"))

import drone_simulator as sim
from drone_simulator import create_inspection_mission, get_drone_status, set_waypoint


def test_create_inspection_mission():
    tid = "test-mission-create"
    sim.reset_session(tid)
    sim.current_thread.set(tid)
    result = create_inspection_mission("North Warehouse", objective="roof inspection")
    assert result["success"] is True
    assert "North Warehouse" in result["mission"]["site_name"]
    status = get_drone_status()
    assert status["mission_status"] == "active"
    assert status["current_mission"] is not None


def test_set_waypoint_on_active_mission():
    tid = "test-waypoint"
    sim.reset_session(tid)
    sim.current_thread.set(tid)
    create_inspection_mission("North Warehouse")
    result = set_waypoint(37.7750, -122.4195, altitude_m=25.0)
    assert result["success"] is True
    assert len(sim.get_session(tid).current_mission["waypoints"]) == 1


def test_return_to_home():
    tid = "test-rth"
    sim.reset_session(tid)
    sim.current_thread.set(tid)
    create_inspection_mission("North Warehouse")
    from drone_simulator import initiate_return_to_home

    result = initiate_return_to_home()
    assert result["success"] is True
    assert sim.get_session(tid).mission_status == "idle"
