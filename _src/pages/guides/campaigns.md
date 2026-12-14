---
title: Run a fault campaign
nav_title: Fault campaigns
description: Run an Opentrons protocol against many realistic hardware failures with one command, then read which lines let wrong plates through.
---

One run with one fault tells you whether your protocol caught that fault that time. A campaign answers the bigger question: across many realistic failures, how often does the protocol hand back a wrong plate without noticing, and which lines let it happen?

`corantic campaign` is a command of the `corantic` program, which runs on your own computer, not in your hosted lab. It runs the protocol in process, with no server and no network, so 120 runs take about a second.

:::tabs
```bash title="Command"
corantic campaign protocols/serial_dilution_ai.py --runs 120 --seed 7
```
```text title="Output"
Wrong result, unnoticed: 49 of 120. Stopped with an error: 60. Caught and recovered: 0. No effect: 11. (1.1 s)
Report: reports/serial_dilution_ai.html
```
:::

## What it does

1. **A clean run.** The protocol runs once with no failure, and it has to pass. If it doesn't, the campaign stops with exit code `1`: a protocol that fails on its own can't be graded.
2. **The faulty runs.** It runs the protocol again, `--runs` times, each with exactly one failure armed at a seeded point, spread evenly over the six failures below and over the whole protocol.
3. **The report.** Every run gets one of four outcomes, and the report puts them together.

The same seed gives the same runs, so a change to the protocol can be compared run for run.

## The six failures

| Failure | What the protocol sees |
|---|---|
| Aspirated air | A normal aspirate that moved no liquid |
| Liquid stayed in the tip | A normal dispense that delivered nothing |
| Tip not seated | A normal pick-up, with no tip attached |
| Overpressure on aspirate | `PipetteOverpressureError`, Opentrons error 3006 |
| Overpressure on dispense | `PipetteOverpressureError`, Opentrons error 3006 |
| Tip pickup failed | `TipPickupFailedError`, Opentrons error 3003 |

The first three are silent: the protocol is told everything went fine.

## The four outcomes

| Outcome | What it means |
|---|---|
| Wrong result, unnoticed | The protocol finished without raising, and a check on the real deck is out of tolerance |
| Stopped with an error | The protocol stopped on an error |
| Caught and recovered | The protocol noticed the failure and still made the plate right |
| No effect | The failure didn't change the plate |

The first is the one that matters: a protocol that says it finished while the experiment is ruined.

## The report

Each campaign writes `<protocol>.html` and `<protocol>.json` into `--out`. Open the HTML in a browser. It gives the wrong-result rate, the protocol's own source with every line marked by what the failures there led to, the lines to fix first with a specific suggestion for each, and every run.

`--render` makes the HTML again from a report's JSON, without running anything:

```bash
corantic campaign --render reports/serial_dilution_ai.json
```

## Options

| Option | Default | What it does |
|---|---|---|
| `--runs N` | `48` | How many faulty runs, spread over the six failures |
| `--seed N` | `7` | Same seed, same failures, same runs |
| `--scenario FILE` | `scenarios/serial_dilution.json` | The starting liquids and the checks |
| `--out DIR` | `reports` | Where the report goes |
| `--lab DIR` | `lab`, or `CORANTIC_LAB` | The instruments' definition files |
| `--render FILE` | | Make the HTML from a report's JSON, without running the protocol |

The scenario can't arm faults of its own: each run's single failure is the campaign's to choose. A scenario that declares faults stops the campaign before it starts, with exit code `2`.

## Exit codes

| Code | Means |
|---|---|
| `0` | The campaign ran and wrote its report |
| `1` | The clean run didn't pass |
| `2` | The lab, the scenario or the protocol couldn't be set up |

## Two protocols, compared

Both protocols ask for the same thing, a 1:2 serial dilution across a plate row, written the way an AI assistant writes them. The second checks the liquid sensor along the way.

| Protocol | Wrong result, unnoticed | Stopped with an error | Caught and recovered | No effect |
|---|---|---|---|---|
| `serial_dilution_ai.py` | 49 of 120 (41%) | 60 | 0 | 11 |
| `serial_dilution_ai_checked.py` | 25 of 120 (21%) | 80 | 4 | 11 |

The checks halve the wrong plates but don't end them, and the checked protocol's report says why: failures inside `mix()` land after its check, the diluent step is never checked, and a retry after liquid stayed in the tip draws the source down twice.

## What a protocol can use

Campaigns run protocols on the same interpreter as the [Programs](/console/programs/) page, not on the `opentrons` package: Corantic checks Opentrons' rules itself. Modules, multi-channel pipettes, and `try`, classes or `with` aren't supported yet.
