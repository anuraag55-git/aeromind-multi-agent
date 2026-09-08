import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "app"))

import drone_simulator as sim
from drone_simulator import (
    CRITICAL_BATTERY,
    LOW_BATTERY,
    create_inspection_mission,
    initiate_return_to_home,
    validate_proposed_action,
)


def test_critical_battery_blocks_mission():
    tid = "test-battery-critical"
    sim.reset_session(tid)
    sim.set_battery_level(CRITICAL_BATTERY - 1, tid)
    sim.current_thread.set(tid)
    result = create_inspection_mission("North Warehouse")
    assert result["success"] is False
    assert "critically low" in result["error"].lower() or "critical" in result["error"].lower()


def test_low_battery_rejects_new_mission_validation():
    tid = "test-battery-low"
    sim.reset_session(tid)
    sim.set_battery_level(20.0, tid)
    sim.current_thread.set(tid)
    validation = validate_proposed_action("create_inspection_mission")
    assert validation["approved"] is False
    assert validation.get("requires_approval") or "25" in validation["reason"]


def test_normal_battery_allows_mission():
    tid = "test-battery-ok"
    sim.reset_session(tid)
    sim.set_battery_level(85.0, tid)
    sim.current_thread.set(tid)
    validation = validate_proposed_action("create_inspection_mission")
    assert validation["approved"] is True
    result = create_inspection_mission("North Warehouse")
    assert result["success"] is True
