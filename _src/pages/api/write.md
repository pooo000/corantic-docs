---
title: Send a command
nav_title: POST /write
description: Run one command on one instrument, optionally tagged with the line of code that sent it.
---

::endpoint POST {{agent}}/write

| Body field | Type | What it is |
|---|---|---|
| `device` | string, required | An instrument id, like `cobot` |
| `command` | string, required | One of its commands, like `pick` |
| `params` | object | The command's parameters. Send `{}` for none. |

| Header | What it is |
|---|---|
| `x-corantic-line` | Optional. The line of your code that sent this call, like `12`. See [line tracing](/api/line-tracing/). |
| `x-corantic-via` | Optional. The function it came through, like `tend`. |

:::tabs
```bash title="Request"
curl -X POST {{agent}}/write \
  -H 'content-type: application/json' \
  -H 'x-corantic-line: 8' \
  -d '{"device": "cobot", "command": "pick", "params": {"slot": "feeder.A1"}}'
```
```json title="Response"
{"command": "pick", "device": "cobot", "result": "ok"}
```
```json title="Refused"
{"error": {"code": "GRIPPER_FULL", "detail": "cobot.volume is 1, needs 0", "kind": "rejected"}}
```
```json title="Fault"
{"error": {"code": "DEVICE_JAMMED", "detail": "cobot stopped during pick, run reset_protective_stop to recover", "kind": "fault"}}
```
:::

## Three outcomes

| Status | `kind` | What happened | What to do |
|---|---|---|---|
| `200` | | The instrument accepted the command | Confirm it with a [sensor read](/guides/catch-failures/) |
| `400` | `rejected` | The lab refused before anything moved: an unknown name, a bad parameter, a limit or a rule | Fix the call |
| `503` | `fault` | The instrument failed, and is now in an error state | Run its reset command, check state, retry |

`200` means the instrument says it did it. A [silent failure](/reference/faults/#silent-failure) also answers `200`. A [late reply](/reference/faults/#late-reply) answers `200` after a delay, so set your client's timeout above a few seconds and read before resending.

## Rules the lab enforces

Beyond limits, some commands only work in the right state. Each refusal names the channel and the value it needed:

| Code | Example `detail` |
|---|---|
| `DOOR_CLOSED` | `cnc.door is 0, needs 1`: the cobot can't reach into a shut mill |
| `GRIPPER_FULL` | `cobot.volume is 1, needs 0`: the cobot already holds a part |
| `NO_PART` | `cnc.A1.volume is 0, needs 1`: nothing in the fixture to cut |
| `LIMIT` | `mm_s 900 mm/s is outside 1 to 250 mm/s` |

[Errors](/api/errors/) lists every code.
