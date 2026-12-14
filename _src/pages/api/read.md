---
title: Read a value
nav_title: POST /read
description: Read one key from one instrument.
---

::endpoint POST {{agent}}/read

| Body field | Type | What it is |
|---|---|---|
| `key` | string, required | A full key, like `feeder.A1.volume`. Keys are listed by [`GET /devices`](/api/devices/). |

:::tabs
```bash title="Request"
curl -X POST {{agent}}/read \
  -H 'content-type: application/json' \
  -d '{"key": "feeder.A1.volume"}'
```
```json title="Response"
{"key": "feeder.A1.volume", "unit": "parts", "value": 1.0}
```
```json title="Error"
{"error": {"code": "UNKNOWN_KEY", "detail": "no readable key feeder.Z9.volume", "kind": "rejected"}}
```
:::

`value` is a number, except `status` keys, which read `"ready"`, or `"error"` until the instrument is recovered:

```json
{"key": "cnc.status", "unit": "", "value": "error"}
```

## Record or sensor

Most keys are the instrument's **record**: what it believes it holds, like `cobot.volume`. Sensor keys read what is **really there**: `cobot.grip`, `cnc.A1.probe`, `cnc.A1.gauge`, `feeder.A1.seen`, `outbin.A1.gauge`, `pipette.seal`, `plate.A1.level`. After a silent failure the two disagree. Here the cobot's record says it holds a part, and the vacuum sensor says the cup is empty:

```json
{"key": "cobot.volume", "unit": "parts", "value": 1.0}
{"key": "cobot.grip",   "unit": "parts", "value": 0.0}
```

[Catch failures](/guides/catch-failures/) lists which sensor confirms which command.

## Faults on reads

A [bad reading](/reference/faults/#bad-reading) fault returns one value outside the channel's range, like `2.68` parts in a one-part slot, with status `200`. Nothing in the lab changed. Check values against the limits in `GET /devices`.
