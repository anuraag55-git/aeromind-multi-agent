# Obstacle Handling

## Detection and Response
- Simulated obstacle sensors trigger when the drone approaches within 5 meters of a known structure edge.
- If an obstacle is detected on the planned path, the Mission Agent must pause and alert the operator.
- Do not attempt to fly through or closely bypass obstacles without Safety Agent clearance.

## Avoidance Protocol
1. Hover in place and capture an inspection image of the obstacle area.
2. Request operator guidance or reroute via a new waypoint at least 10 meters offset.
3. If obstacle blocks the return path, initiate return-to-home at increased altitude.

## Restricted Zones
- Never fly over active personnel without operator approval.
- Maintain minimum 3-meter horizontal clearance from power lines and antennas.
