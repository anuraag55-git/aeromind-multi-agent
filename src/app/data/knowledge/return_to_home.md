# Return-to-Home (RTH) Procedures

## When to Initiate RTH
- Battery falls below 25% (mandatory below 15%).
- Loss of GPS signal for more than 10 seconds.
- Obstacle detected within 3 meters on the flight path.
- Operator requests abort or return.
- Safety Agent rejects a proposed high-risk action.

## RTH Behavior (Simulated)
1. Drone climbs to minimum RTH altitude (30 meters) if below that threshold.
2. Drone navigates directly to the home point at base station coordinates.
3. Mission status changes to `returning`.
4. Upon landing, mission status changes to `idle`.

## High-Risk Actions Requiring Operator Approval
- Flying beyond visual line of sight (BVLOS).
- Operating below 10 meters near structures.
- Continuing mission when battery is below 25%.
