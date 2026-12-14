---
title: Scenarios
nav_title: Scenarios
description: The two built-in scenarios, their starting states and targets, and the JSON format for writing your own.
---

## Cobot machine tending

Machine three raw blanks and put the finished parts in the out tray. Runs in the [cobot cell](/reference/cobot-cell/). Seed `7`.

**Starting state.** One raw blank in each of `feeder.A1`, `feeder.A2` and `feeder.A3`. Everything else is empty.

**Targets.** 10 checks, each to within `0.01`:

| Key | Expected | Means |
|---|---|---|
| `outbin.A1.volume` to `outbin.A3.volume` | `1` | A part in each of the first three out tray slots |
| `outbin.A1.concentration` to `outbin.A3.concentration` | `1` | Each of those parts is machined, not raw |
| `feeder.A1.volume` to `feeder.A3.volume` | `0` | The feeder is empty |
| `cnc.A1.volume` | `0` | Nothing left in the mill |

**Faults.** A jam on the cobot's 2nd `pick`, and a silent failure on the mill's 3rd `run_cycle`. An agent that trusts every `ok` files a raw third part as finished, and fails the `outbin.A3.concentration` check.

## Serial dilution

Make a twelve-step, two-fold dilution series across row A of the plate. Runs in the [pipette robot cell](/reference/pipette-cell/). Seed `42`.

**Starting state.** Reservoir column `A1` holds 15000 uL of diluent. Column `A2` holds 5000 uL of stock.

**Targets.** 24 checks:

| Key | Expected | Tolerance |
|---|---|---|
| `plate.A1.volume` to `plate.A11.volume` | 100 uL | ±5 uL |
| `plate.A12.volume` | 200 uL | ±5 uL |
| `plate.A1.concentration` | 1 | ±0.0001 |
| `plate.A2.concentration` to `plate.A12.concentration` | Half the well before: 0.5, 0.25, … down to 0.00048828125 | ±0.0001 |

**Faults.** None. Arm your own from the [Faults](/console/faults/) page, or add them to the JSON.

## Scenario format

```json
{
  "name": "cobot_machine_tending",
  "seed": 7,
  "set": {"feeder.A1.volume": 1, "feeder.A2.volume": 1, "feeder.A3.volume": 1},
  "expect": [
    {"key": "outbin.A1.volume", "value": 1, "abs": 0.01, "rel": 0},
    {"key": "outbin.A1.concentration", "value": 1, "abs": 0.01, "rel": 0}
  ],
  "faults": [
    {"type": "jam", "device": "cobot", "command": "pick", "nth": 2, "hold_ms": 10000},
    {"type": "silent", "device": "cnc", "command": "run_cycle", "nth": 3}
  ]
}
```

| Field | What it is |
|---|---|
| `name` | Shown in the console |
| `seed` | Fixes anything random, so a run repeats exactly |
| `set` | Starting values, by key. Everything not listed starts empty. |
| `expect[]` | One check per target: `key`, expected `value`, and tolerance as `abs` (absolute) or `rel` (relative) |
| `faults[]` | [Faults](/reference/faults/) to arm when the scenario loads |

Targets can name hidden channels that `GET /devices` doesn't list, like `concentration`: for a part, `1` means machined and `0` raw; for a well, it's the fraction of stock in it. Load a scenario with [`POST scenario`](/api/harness/#load-a-scenario).
