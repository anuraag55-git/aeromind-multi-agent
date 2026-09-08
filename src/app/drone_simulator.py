"""Simulated drone state and inspection tools. Does NOT control real hardware."""

from __future__ import annotations

import contextvars
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

CRITICAL_BATTERY = 15.0
LOW_BATTERY = 25.0
MIN_LAUNCH_BATTERY = 30.0

current_thread: contextvars.ContextVar[str] = contextvars.ContextVar("thread_id", default="default")

SESSIONS_FILE = Path(__file__).parent / "data" / "sessions.json"


@dataclass
class SessionState:
    drone_id: str = "DRONE-001"
    current_mission: Optional[dict] = None
    mission_status: str = "idle"  # idle | active | returning | aborted | awaiting_approval
    active_agent: str = "unknown"
    battery_level: float = 85.0
    location: dict = field(default_factory=lambda: {
        "lat": 37.7749, "lng": -122.4194, "site": "North Warehouse Base",
    })
    pending_action: Optional[dict] = None
    captured_images: list = field(default_factory=list)
    operator_alerts: list = field(default_factory=list)


_sessions: dict[str, SessionState] = {}


def _load_sessions() -> None:
    if SESSIONS_FILE.exists():
        raw = json.loads(SESSIONS_FILE.read_text(encoding="utf-8"))
        for tid, data in raw.items():
            _sessions[tid] = SessionState(**data)


def _save_sessions() -> None:
    SESSIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SESSIONS_FILE.write_text(
        json.dumps({k: asdict(v) for k, v in _sessions.items()}, indent=2),
        encoding="utf-8",
    )


def save_session() -> None:
    _save_sessions()


def get_session(thread_id: Optional[str] = None) -> SessionState:
    tid = thread_id or current_thread.get()
    if tid not in _sessions:
        _sessions[tid] = SessionState()
        _save_sessions()
    return _sessions[tid]


def reset_session(thread_id: str) -> None:
    _sessions[thread_id] = SessionState()
    _save_sessions()


def set_active_agent(agent: str, thread_id: Optional[str] = None) -> None:
    session = get_session(thread_id)
    session.active_agent = agent
    _save_sessions()


def get_drone_status() -> dict[str, Any]:
    s = get_session()
    return {
        "drone_id": s.drone_id,
        "mission_status": s.mission_status,
        "current_mission": s.current_mission,
        "battery_level": s.battery_level,
        "location": s.location,
        "pending_action": s.pending_action,
    }


def get_battery_level() -> dict[str, Any]:
    s = get_session()
    level = s.battery_level
    status = "normal"
    if level < CRITICAL_BATTERY:
        status = "critical"
    elif level < LOW_BATTERY:
        status = "low"
    return {"battery_level": level, "status": status, "unit": "percent"}


def get_drone_location() -> dict[str, Any]:
    s = get_session()
    return {"drone_id": s.drone_id, **s.location}


def _battery_allows_mission() -> tuple[bool, str]:
    level = get_session().battery_level
    if level < CRITICAL_BATTERY:
        return False, f"Battery critically low ({level}%). Mission blocked. Initiate return-to-home."
    if level < MIN_LAUNCH_BATTERY:
        return False, f"Battery at {level}%. Minimum {MIN_LAUNCH_BATTERY}% required to start a mission."
    return True, ""


def create_inspection_mission(site_name: str, objective: str = "general inspection") -> dict[str, Any]:
    ok, reason = _battery_allows_mission()
    if not ok:
        return {"success": False, "error": reason, "requires_rth": get_session().battery_level < CRITICAL_BATTERY}

    s = get_session()
    mission = {
        "mission_id": f"M-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        "site_name": site_name,
        "objective": objective,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "waypoints": [],
    }
    s.current_mission = mission
    s.mission_status = "active"
    s.battery_level = max(0, s.battery_level - 5)
    _save_sessions()
    return {"success": True, "mission": mission, "message": f"Inspection mission created for {site_name}."}


def set_waypoint(lat: float, lng: float, altitude_m: float = 25.0) -> dict[str, Any]:
    s = get_session()
    if s.mission_status not in ("active", "awaiting_approval"):
        return {"success": False, "error": "No active mission. Create a mission first."}

    if s.battery_level < LOW_BATTERY:
        return {"success": False, "error": f"Battery low ({s.battery_level}%). Only RTH permitted.", "blocked_by": "battery"}

    if altitude_m < 15.0:
        return {
            "success": False,
            "error": "Waypoint below 15m near structures requires operator approval.",
            "requires_approval": True,
            "proposed_action": {"type": "set_waypoint", "lat": lat, "lng": lng, "altitude_m": altitude_m},
        }

    if not s.current_mission:
        s.current_mission = {"waypoints": []}
    wp = {"lat": lat, "lng": lng, "altitude_m": altitude_m}
    s.current_mission.setdefault("waypoints", []).append(wp)
    s.battery_level = max(0, s.battery_level - 2)
    _save_sessions()
    return {"success": True, "waypoint": wp, "message": "Waypoint added to active mission."}


def capture_inspection_image(label: str = "inspection") -> dict[str, Any]:
    s = get_session()
    image_id = f"IMG-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    record = {"image_id": image_id, "label": label, "location": dict(s.location)}
    s.captured_images.append(record)
    s.battery_level = max(0, s.battery_level - 1)
    _save_sessions()
    return {"success": True, "image": record, "message": f"Captured simulated image {image_id}."}


def initiate_return_to_home() -> dict[str, Any]:
    s = get_session()
    s.mission_status = "returning"
    s.pending_action = None
    _save_sessions()
    s.mission_status = "idle"
    s.current_mission = None
    _save_sessions()
    return {"success": True, "message": "Return-to-home initiated. Drone landed at base.", "mission_status": "idle"}


def abort_mission(reason: str = "operator request") -> dict[str, Any]:
    s = get_session()
    s.mission_status = "aborted"
    s.pending_action = None
    _save_sessions()
    return {"success": True, "message": f"Mission aborted: {reason}.", "mission_status": "aborted"}


def alert_operator(message: str, severity: str = "info") -> dict[str, Any]:
    s = get_session()
    alert = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "message": message,
        "severity": severity,
    }
    s.operator_alerts.append(alert)
    _save_sessions()
    return {"success": True, "alert": alert}


def validate_proposed_action(action_type: str, **kwargs) -> dict[str, Any]:
    """Safety validation for proposed mission actions."""
    s = get_session()
    battery = s.battery_level

    if battery < CRITICAL_BATTERY:
        return {
            "approved": False,
            "reason": f"Battery critically low ({battery}%). All mission actions rejected.",
            "recommendation": "initiate_return_to_home",
        }

    if action_type == "create_inspection_mission" and battery < LOW_BATTERY:
        return {
            "approved": False,
            "reason": f"Battery at {battery}% — below 25% safety threshold for new missions.",
            "requires_approval": True,
            "recommendation": "initiate_return_to_home",
        }

    altitude = kwargs.get("altitude_m")
    if action_type == "set_waypoint" and altitude is not None and altitude < 15.0:
        return {
            "approved": False,
            "reason": f"Waypoint altitude {altitude}m is high-risk near structures.",
            "requires_approval": True,
        }

    if action_type in ("create_inspection_mission", "set_waypoint") and battery < MIN_LAUNCH_BATTERY:
        return {
            "approved": False,
            "reason": f"Battery at {battery}% — below minimum launch level ({MIN_LAUNCH_BATTERY}%).",
        }

    return {"approved": True, "reason": "Action passes safety checks."}


def apply_pending_action(thread_id: Optional[str] = None) -> dict[str, Any]:
    s = get_session(thread_id)
    if not s.pending_action:
        return {"success": False, "error": "No pending action."}
    action = s.pending_action
    s.pending_action = None
    s.mission_status = "active"
    _save_sessions()
    if action["type"] == "set_waypoint":
        return set_waypoint(action["lat"], action["lng"], action["altitude_m"])
    return {"success": True, "executed": action}


def set_battery_level(level: float, thread_id: Optional[str] = None) -> None:
    """Test helper to simulate battery levels."""
    s = get_session(thread_id)
    s.battery_level = level
    _save_sessions()


_load_sessions()
