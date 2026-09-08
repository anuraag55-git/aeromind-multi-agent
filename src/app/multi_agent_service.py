"""AeroMind multi-agent LangGraph orchestration for simulated drone inspection."""

from __future__ import annotations

from typing import Annotated, Any, Literal

from colorama import Fore, Style
from langchain_core.tools import tool
from langchain_core.tools.base import InjectedToolCallId
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import InjectedState, create_react_agent
from langgraph.types import Command, interrupt

import drone_simulator as sim
from drone_simulator import (
    CRITICAL_BATTERY,
    abort_mission,
    alert_operator,
    capture_inspection_image,
    create_inspection_mission,
    get_battery_level,
    get_drone_location,
    get_drone_status,
    initiate_return_to_home,
    set_waypoint,
    validate_proposed_action,
)
from knowledge_base import search_inspection_knowledge
from llm_config import model
from vision import analyze_inspection_image

local_interactive_mode = False


def _transfer_msg(agent: str) -> None:
    if local_interactive_mode:
        print(Fore.LIGHTMAGENTA_EX + f"transfer_to_{agent}..." + Style.RESET_ALL)


def create_agent_transfer(*, agent_name: str):
    tool_name = f"transfer_to_{agent_name}"

    @tool(tool_name)
    def transfer_to_agent(
        state: Annotated[dict, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId],
    ):
        """Hand off to another AeroMind agent."""
        tool_message = {
            "role": "tool",
            "content": f"Successfully transferred to {agent_name}",
            "name": tool_name,
            "tool_call_id": tool_call_id,
        }
        _transfer_msg(agent_name)
        sim.set_active_agent(agent_name)
        return Command(
            goto=agent_name,
            graph=Command.PARENT,
            update={"messages": state["messages"] + [tool_message]},
        )

    return transfer_to_agent


# --- Tools -------------------------------------------------------------------

@tool
def tool_get_drone_status() -> dict:
    """Get current simulated drone status including mission and battery."""
    return get_drone_status()


@tool
def tool_get_battery_level() -> dict:
    """Get the simulated drone battery level and status."""
    return get_battery_level()


@tool
def tool_get_drone_location() -> dict:
    """Get the simulated drone GPS location and site name."""
    return get_drone_location()


@tool
def tool_search_inspection_knowledge(query: str) -> list[dict[str, Any]]:
    """Search inspection/safety knowledge base using RAG. Input: user question as string."""
    return search_inspection_knowledge(query)


@tool
def tool_create_inspection_mission(site_name: str, objective: str = "general inspection") -> dict:
    """Create a simulated inspection mission for a site. Requires Safety validation for low battery."""
    validation = validate_proposed_action("create_inspection_mission")
    if not validation.get("approved"):
        if validation.get("requires_approval"):
            session = sim.get_session()
            session.pending_action = {"type": "create_inspection_mission", "site_name": site_name, "objective": objective}
            session.mission_status = "awaiting_approval"
            sim.save_session()
            return {"success": False, "validation": validation, "message": "High-risk: operator approval required."}
        return {"success": False, "validation": validation}
    return create_inspection_mission(site_name, objective)


@tool
def tool_set_waypoint(lat: float, lng: float, altitude_m: float = 25.0) -> dict:
    """Add a waypoint to the active mission. Low altitude may require operator approval."""
    validation = validate_proposed_action("set_waypoint", altitude_m=altitude_m)
    if not validation.get("approved"):
        result = set_waypoint(lat, lng, altitude_m)
        if result.get("requires_approval"):
            session = sim.get_session()
            session.pending_action = result["proposed_action"]
            session.mission_status = "awaiting_approval"
            sim.save_session()
            interrupt({"type": "operator_approval", "action": result["proposed_action"], "reason": validation["reason"]})
        return {"success": False, "validation": validation, **result}
    return set_waypoint(lat, lng, altitude_m)


@tool
def tool_capture_inspection_image(label: str = "inspection") -> dict:
    """Capture a simulated inspection image at the current drone location."""
    return capture_inspection_image(label)


@tool
def tool_initiate_return_to_home() -> dict:
    """Initiate simulated return-to-home and land at base."""
    return initiate_return_to_home()


@tool
def tool_abort_mission(reason: str = "operator request") -> dict:
    """Abort the current simulated mission."""
    return abort_mission(reason)


@tool
def tool_alert_operator(message: str, severity: str = "warning") -> dict:
    """Send an alert to the human operator."""
    return alert_operator(message, severity)


@tool
def tool_validate_safety(action_type: str, details: str = "") -> dict:
    """Validate whether a proposed action is safe given battery and mission state."""
    kwargs = {}
    if "altitude" in details.lower():
        for token in details.replace("m", " ").split():
            try:
                kwargs["altitude_m"] = float(token)
                break
            except ValueError:
                continue
    return validate_proposed_action(action_type, **kwargs)


@tool
def tool_analyze_inspection_image(image_path: str) -> dict:
    """Analyze an inspection image file at the given path. Uses mock VLM in local demo."""
    return analyze_inspection_image(image_path)


# --- Agents ------------------------------------------------------------------

router_tools = [
    create_agent_transfer(agent_name="knowledge_agent"),
    create_agent_transfer(agent_name="vision_agent"),
    create_agent_transfer(agent_name="mission_agent"),
    create_agent_transfer(agent_name="safety_agent"),
]

mission_router_agent = create_react_agent(
    model,
    router_tools,
    state_modifier=(
        "You are the Mission Router for AeroMind autonomous inspection. "
        "Route user requests to the correct specialist agent using transfer tools. "
        "Knowledge/procedures/safety docs → knowledge_agent. "
        "Image analysis or visual inspection → vision_agent. "
        "Drone status, battery, missions, waypoints, capture, RTH, abort → mission_agent. "
        "Safety checks, 'is it safe', approvals, risk → safety_agent. "
        "Ask concise clarifying questions when needed. Do not explain internal routing."
    ),
)

knowledge_agent = create_react_agent(
    model,
    [
        tool_search_inspection_knowledge,
        create_agent_transfer(agent_name="mission_agent"),
        create_agent_transfer(agent_name="safety_agent"),
        create_agent_transfer(agent_name="mission_router_agent"),
    ],
    state_modifier=(
        "You are the Knowledge Agent. Answer questions about drone inspection procedures, "
        "battery safety, RTH, obstacles, and operator approval using search_inspection_knowledge. "
        "Always search the knowledge base before answering procedural questions."
    ),
)

vision_agent = create_react_agent(
    model,
    [
        tool_analyze_inspection_image,
        tool_capture_inspection_image,
        create_agent_transfer(agent_name="mission_agent"),
        create_agent_transfer(agent_name="safety_agent"),
        create_agent_transfer(agent_name="mission_router_agent"),
    ],
    state_modifier=(
        "You are the Vision Agent. When the user provides an image path, call tool_analyze_inspection_image. "
        "Clearly state that local demo uses a MOCK analyzer, not a real VLM. "
        "Summarize simulated findings and recommend follow-up actions."
    ),
)

mission_agent = create_react_agent(
    model,
    [
        tool_get_drone_status,
        tool_get_battery_level,
        tool_get_drone_location,
        tool_create_inspection_mission,
        tool_set_waypoint,
        tool_capture_inspection_image,
        tool_initiate_return_to_home,
        tool_abort_mission,
        tool_alert_operator,
        create_agent_transfer(agent_name="safety_agent"),
        create_agent_transfer(agent_name="knowledge_agent"),
        create_agent_transfer(agent_name="mission_router_agent"),
    ],
    state_modifier=(
        "You are the Mission Agent for simulated drone operations. "
        "Use tools for status, battery, location, missions, waypoints, capture, RTH, and abort. "
        "Never claim to control real hardware. "
        "If an action is rejected or requires approval, transfer to safety_agent."
    ),
)

safety_agent = create_react_agent(
    model,
    [
        tool_validate_safety,
        tool_get_battery_level,
        tool_initiate_return_to_home,
        tool_abort_mission,
        tool_alert_operator,
        create_agent_transfer(agent_name="mission_agent"),
        create_agent_transfer(agent_name="mission_router_agent"),
    ],
    state_modifier=(
        "You are the Safety Agent. Validate proposed actions, reject unsafe ones, "
        f"and require operator approval for high-risk actions. "
        f"Battery below {CRITICAL_BATTERY}%: reject all forward mission actions and recommend RTH. "
        "Use tool_validate_safety and tool_get_battery_level before approving missions."
    ),
)


# --- Graph nodes -------------------------------------------------------------

def _set_thread(config) -> str:
    thread_id = config["configurable"].get("thread_id", "default")
    sim.current_thread.set(thread_id)
    return thread_id


def call_mission_router(state: MessagesState, config) -> Command[Literal["mission_router_agent", "knowledge_agent", "vision_agent", "mission_agent", "safety_agent", "human"]]:
    thread_id = _set_thread(config)
    session = sim.get_session(thread_id)
    active = session.active_agent

    if active not in ("unknown", "mission_router", "mission_router_agent"):
        target = active if active.endswith("_agent") else f"{active}_agent"
        if target in ("knowledge_agent", "vision_agent", "mission_agent", "safety_agent"):
            return Command(update=state, goto=target)

    response = mission_router_agent.invoke(state)
    sim.set_active_agent("mission_router", thread_id)
    return Command(update=response, goto="human")


def call_knowledge_agent(state: MessagesState, config) -> Command[Literal["human"]]:
    _set_thread(config)
    sim.set_active_agent("knowledge_agent")
    response = knowledge_agent.invoke(state)
    return Command(update=response, goto="human")


def call_vision_agent(state: MessagesState, config) -> Command[Literal["human"]]:
    _set_thread(config)
    sim.set_active_agent("vision_agent")
    response = vision_agent.invoke(state)
    return Command(update=response, goto="human")


def call_mission_agent(state: MessagesState, config) -> Command[Literal["human"]]:
    _set_thread(config)
    sim.set_active_agent("mission_agent")
    response = mission_agent.invoke(state)
    return Command(update=response, goto="human")


def call_safety_agent(state: MessagesState, config) -> Command[Literal["human"]]:
    _set_thread(config)
    sim.set_active_agent("safety_agent")
    response = safety_agent.invoke(state)
    return Command(update=response, goto="human")


def human_node(state: MessagesState, config) -> None:
    """Pause for next user message (human-in-the-loop)."""
    interrupt(value="Ready for operator input.")
    return None


# --- Graph compile -----------------------------------------------------------

builder = StateGraph(MessagesState)
builder.add_node("mission_router_agent", call_mission_router)
builder.add_node("knowledge_agent", call_knowledge_agent)
builder.add_node("vision_agent", call_vision_agent)
builder.add_node("mission_agent", call_mission_agent)
builder.add_node("safety_agent", call_safety_agent)
builder.add_node("human", human_node)

builder.add_edge(START, "mission_router_agent")

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)


def interactive_chat():
    global local_interactive_mode
    local_interactive_mode = True
    import uuid
    from langchain.schema import AIMessage

    thread_config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    print("AeroMind — Simulated Autonomous Inspection Intelligence")
    print("Type 'exit' to quit.\n")

    user_input = input("Operator: ")
    while user_input.lower() != "exit":
        input_message = {"messages": [{"role": "user", "content": user_input}]}
        for update in graph.stream(input_message, config=thread_config, stream_mode="updates"):
            for node_id, value in update.items():
                if isinstance(value, dict) and value.get("messages"):
                    last = value["messages"][-1]
                    if isinstance(last, AIMessage):
                        print(f"{node_id}: {last.content}\n")
        user_input = input("Operator: ")


if __name__ == "__main__":
    interactive_chat()
