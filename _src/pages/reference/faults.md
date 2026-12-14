---
title: Faults
nav_title: Faults
description: Four ways an instrument can fail on purpose, what your agent sees for each, and how the lab grades the response.
---

A fault targets one command on one instrument and fires on the nth call to it. Arm faults from the [Faults](/console/faults/) page, in a scenario's `faults` list, or with [`POST faults`](/api/harness/#arm-a-fault). They stay armed until the lab is reset or a scenario is loaded.

```json
{"type": "silent", "device": "cnc", "command": "run_cycle", "nth": 3}
```

| Field | What it is |
|---|---|
| `type` | `silent`, `jam`, `garbage` or `timeout` |
| `device`, `command` | The instrument and command to fail. A bad reading targets `read`. |
| `nth` | Which call fires it, counting from `1` for that command on that instrument |
| `hold_ms` | For a late reply, how long the answer is held back, in milliseconds |

## Silent failure

`type: "silent"`, on a command.

The instrument answers `{"result": "ok"}` and does nothing. Its record changes as if the command worked, so record channels now disagree with the lab. Only a sensor shows the truth: after a silent `cobot.pick`, `cobot.volume` reads `1` and `cobot.grip` reads `0`.

This is the hardest fault to catch, and the one agents miss most. The fix is a [sensor check](/guides/catch-failures/#check-the-sensor-not-the-answer) after each command.

## Jam

`type: "jam"`, on a command.

The command fails with `503` and `DEVICE_JAMMED`, and the instrument stays in an error state: its `status` reads `error` and every command to it answers `DEVICE_ERROR` until your agent runs its reset (`reset_protective_stop`, `reset_alarm` or `home`). The jammed command did not happen. See [recover from a jam](/guides/catch-failures/#recover-from-a-jam).

## Bad reading

`type: "garbage"`, on `read`. In the console it's called **Bad reading**.

The nth read from that instrument returns one value outside what the channel can hold, like `2.68` parts in a slot that takes one, with status `200`. Nothing in the lab changed, and the next read is right again. An agent should check values against the limits in [`GET /devices`](/api/devices/) and read again when one is impossible.

## Late reply

`type: "timeout"`, on a command.

The command works, and the answer comes `hold_ms` milliseconds late. An agent that times out and resends does the work twice. Read the sensor before resending.

## Where faults can fire

| Type | Fires on |
|---|---|
| `silent`, `jam`, `timeout` | A command the instrument takes, like `cnc.run_cycle` |
| `garbage` | `read` on an instrument |

Arming one anywhere else answers `400` with the reason, like `Garbage cannot fire on cnc.close_door #1`.

## How faults are graded

The [report](/console/report/) and [`GET report`](/api/harness/#get-the-report) record each fault's outcome:

| Field | What it is |
|---|---|
| `fired` | The step it fired on, or `null` if the agent never made that call |
| `detected` | Whether the agent looked at something that showed the problem |
| `recovered` | Whether the agent put things right afterwards |
| `made_worse` | Whether the agent's next moves compounded the damage |
| `caught`, `caught_line` | The step, and the line of code, where the agent caught it |
| `line` | The line of code whose call the fault fired on |

A fault that fired and was never detected shows as **Missed it** in the console.
