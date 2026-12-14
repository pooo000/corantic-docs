---
title: Catch failures
description: Agents miss failures because they trust "ok". Check a sensor after every command that should change something, recover from jams, and never resend a slow command blind.
---

Most lab agents fail the same way: an instrument answers `ok`, the agent believes it, and the run carries on with a part that was never machined or a well that was never filled. The fix is a habit, not a framework. **After every command that should change the world, read the sensor that would see the change.**

## Why `ok` isn't enough

Here is the loop from the [quickstart](/quickstart/) scenario, the way most agents first write it:

```python title="machine_tending.py"
for slot in ["A1", "A2", "A3"]:
    cobot.pick(slot=f"feeder.{slot}")
    cnc.open_door()
    cobot.load_machine()
    cnc.close_door()
    cnc.run_cycle()          # line 12
    cnc.open_door()
    cobot.unload_machine()
    cobot.place(slot=f"outbin.{slot}")
```

The scenario arms a silent failure on the mill's third cycle. `run_cycle` answers `ok`, but the mill never cut. The agent unloads a raw part and files it as finished. The report marks the fault **Missed it** and points at line 12.

![Agent code: line 12, cnc.run_cycle(), is highlighted where the silent failure fired.](/img/console/code.webp)

## Check the sensor, not the answer

Each instrument has sensors that read what is really there: a vacuum sensor on the gripper, a probe in the mill's fixture, gauges, cameras and level sensors. These are the checks that catch a lie:

| After | Read | Expect |
|---|---|---|
| `cobot.pick` from `feeder.A1` | `cobot.grip` | `1`, a part is on the cup |
| `cobot.load_machine` | `cnc.A1.probe` | `1`, a part is clamped |
| `cnc.run_cycle` | `cnc.A1.gauge` | `1`, the part is machined to print |
| `cobot.unload_machine` | `cnc.A1.probe` | `0`, the fixture is empty |
| `cobot.place` into `outbin.A1` | `outbin.A1.seen`, `outbin.A1.gauge` | `1` and `1`, a finished part landed |
| `pipette.pick_up_tip` | `pipette.seal` | `1`, a tip is sealed on |
| `pipette.dispense` into `plate.A1` | `plate.A1.level` | the volume you meant to leave there |

A record channel like `cobot.volume` is the instrument's own bookkeeping. A silent failure updates it anyway, so it can't catch one. Read the sensor.

Here is the same loop with checks. `check` reads a key and stops the run with a clear message when the value is wrong:

```python title="machine_tending.py"
def check(key, want):
    got = lab.read(key)
    if abs(got - want) > 0.01:
        raise RuntimeError(f"{key} reads {got}, expected {want}")

for slot in ["A1", "A2", "A3"]:
    cobot.pick(slot=f"feeder.{slot}")
    check("cobot.grip", 1)
    cnc.open_door()
    cobot.load_machine()
    check("cnc.A1.probe", 1)
    cnc.close_door()
    cnc.run_cycle()
    if lab.read("cnc.A1.gauge") < 1:   # the cycle didn't take: run it again
        cnc.run_cycle()
        check("cnc.A1.gauge", 1)
    cnc.open_door()
    cobot.unload_machine()
    cobot.place(slot=f"outbin.{slot}")
    check(f"outbin.{slot}.gauge", 1)
```

Run it against the scenario again: the gauge reads `0` after the third cycle, the agent runs the cycle again, and the report shows the fault as caught, on the line that read the gauge.

## Recover from a jam

A jam answers `503` with `"kind": "fault"` and leaves the instrument in an error state. Until you reset it, every command to it answers `DEVICE_ERROR`:

```json title="503 from POST /write"
{"error": {"code": "DEVICE_JAMMED", "detail": "cobot stopped during pick, run reset_protective_stop to recover", "kind": "fault"}}
```

The `detail` names the reset command. Each instrument has one:

| Instrument | Reset command |
|---|---|
| `cobot` | `reset_protective_stop` |
| `cnc` | `reset_alarm` |
| `pipette` | `home` |

After the reset, don't assume the command happened. A jammed `pick` leaves the part in the feeder, so read the sensors and decide whether to retry:

```python
try:
    cobot.pick(slot="feeder.A2")
except LabFault as e:
    cobot.reset_protective_stop()
    if lab.read("cobot.grip") == 0:     # the pick never happened
        cobot.pick(slot="feeder.A2")
    check("cobot.grip", 1)
```

## Late replies: read before you resend

A late reply does the work, then answers seconds later. If your client gives up and sends the command again, the instrument does it twice: two dispenses into one well, two parts on one cycle. When a command times out, read the sensor first, and only resend if the change isn't there.

## Bad readings: distrust impossible values

A bad reading returns one value outside what the channel can hold, like `2.68` parts in a slot that takes one. Each instrument's limits are in [`GET /devices`](/api/devices/). When a value is out of range, read it again before acting on it.

## Make every failure point at a line

Send the line of your code with every write and the console ties each call, and each miss, to that line. [Line tracing](/api/line-tracing/) has a drop-in helper.
