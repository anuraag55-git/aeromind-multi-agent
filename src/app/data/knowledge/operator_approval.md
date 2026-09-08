# Operator Approval Requirements

## Actions Requiring Explicit Operator Approval
The following high-risk actions require human-in-the-loop approval before execution:
- Creating a new inspection mission when battery is between 15% and 25%.
- Adding waypoints below 15 meters altitude near structures.
- Continuing an active mission after a Safety Agent warning.
- Overriding a Safety Agent rejection.
- BVLOS operations beyond 500 meters from the base station.

## Approval Workflow
1. Mission or Safety Agent proposes the action and pauses the graph.
2. Operator responds with approval or rejection in the chat interface.
3. If approved, the pending action executes; if rejected, mission status returns to safe idle or RTH.

## Documentation
- Log all approval decisions with timestamp and operator ID.
- Rejected actions must include the Safety Agent reason in the operator alert.
