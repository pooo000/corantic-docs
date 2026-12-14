---
title: Scenarios
nav_title: Scenarios
description: Load a scenario to reset the lab to its starting state, arm its faults and grade the run against its targets.
---

**Scenarios** lists the scenarios you can load, with their seed and number of targets. Choose one to see its starting state, its targets with their tolerances, and the faults it arms.

![Scenarios: Cobot machine tending is loaded. Its starting state puts one part in each of feeder A1 to A3.](/img/console/scenarios.webp)

**Load** (or **Load again** for the one already loaded) resets the lab to the starting state and arms the scenario's faults. Anything your agent did before is cleared, and the run number goes up by one.

Corantic ships two scenarios:

| Scenario | Cell | Targets | Faults it arms |
|---|---|---|---|
| Cobot machine tending | [Cobot cell](/reference/cobot-cell/) | 10 | A jam on the cobot's 2nd `pick`, a silent failure on the mill's 3rd `run_cycle` |
| Serial dilution | [Pipette robot cell](/reference/pipette-cell/) | 24 | None |

Each is described in full in [Scenarios](/reference/scenarios/). To load your own, send its JSON to [`POST scenario`](/api/harness/#load-a-scenario).
