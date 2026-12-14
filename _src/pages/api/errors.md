---
title: Errors
nav_title: Errors
description: Every device API error has a code, a detail that says what was wrong, and a kind that says whether to fix the call or recover the instrument.
---

Device API errors share one shape:

```json
{"error": {"code": "LIMIT", "detail": "mm_s 900 mm/s is outside 1 to 250 mm/s", "kind": "rejected"}}
```

| Field | What it is |
|---|---|
| `code` | What went wrong, from the tables below |
| `detail` | A sentence for people and models: the value that was wrong and what it needed |
| `kind` | `rejected` or `fault` |

## Rejected: fix the call

Status `400`. The lab refused before anything moved, so it's always safe to fix the call and send it again.

| Code | Means | Example `detail` |
|---|---|---|
| `UNKNOWN_KEY` | No such key to read | `no readable key feeder.Z9.volume` |
| `UNKNOWN_DEVICE` | No such instrument | `robot has no command pick` |
| `UNKNOWN_COMMAND` | The instrument has no such command | `cnc has no command explode` |
| `BAD_PARAMS` | A parameter is missing or the wrong type | `missing parameter slot` |
| `UNKNOWN_WELL` | A slot or well the command can't reach | `plate.A1 is not a well pick can reach` |
| `LIMIT` | A number outside its range | `mm_s 900 mm/s is outside 1 to 250 mm/s` |
| `DOOR_CLOSED` | The mill's door needs to be open | `cnc.door is 0, needs 1` |
| `GRIPPER_FULL` | The cobot already holds a part | `cobot.volume is 1, needs 0` |
| `NO_PART` | There's no part where the command needs one | `cnc.A1.volume is 0, needs 1` |

Rule codes like `DOOR_CLOSED` name the channel and the value it needed, so an agent can read that channel and fix the state.

## Fault: recover the instrument

Status `503`. The instrument failed and is in an error state: its `status` key reads `error`.

| Code | Means | Example `detail` |
|---|---|---|
| `DEVICE_JAMMED` | A [jam](/reference/faults/#jam) fired on this call | `cnc stopped during open_door, run reset_alarm to recover` |
| `DEVICE_ERROR` | The instrument is still in an error state | `cnc is in an error state, run reset_alarm first` |

Run the reset command the `detail` names (`reset_protective_stop` for the cobot, `reset_alarm` for the mill, `home` for the pipette), then read the sensors before retrying: the failed command did not happen.

## Harness errors

The [harness API](/api/harness/) answers `400` with a plain message, like `{"error": "unknown device nope"}`, and `422` when the JSON has the wrong shape, like an unknown fault type.

## Through MCP

Over [MCP](/api/mcp/), the same error JSON comes back as the tool result's text, with `isError: true`.
