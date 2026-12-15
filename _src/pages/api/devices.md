---
title: List devices
nav_title: GET /devices
description: Every instrument in the lab, with the keys it reads, the commands it takes and its limits.
---

::endpoint GET {{agent}}/devices

Start here. An agent that reads this once knows every key and command it can use, with units and ranges, so it doesn't have to guess.

:::tabs
```bash title="Request"
curl {{agent}}/devices
```
```json title="Response"
{
  "devices": [
    {
      "id": "cnc",
      "type": "cnc_mill",
      "description": "Three-axis CNC mill with an automatic door and a single-part fixture (A1). The spindle only runs with the door shut.",
      "reads": [
        {"key": "cnc.door", "unit": "state", "description": "1 when the door is open, 0 when shut."},
        {"key": "cnc.A1.volume", "unit": "parts", "description": "Parts in the fixture."},
        {"key": "cnc.A1.probe", "unit": "parts", "description": "Touch probe on the fixture: 1 when a part is clamped."},
        {"key": "cnc.A1.gauge", "unit": "fraction", "description": "In-process gauge: 1 when the part in the fixture is machined to print, 0 when raw."},
        {"key": "cnc.status", "unit": "", "description": "ready, or error until recovered."}
      ],
      "writes": [
        {"command": "reset_alarm", "params": {}, "description": "Clear a machine alarm."},
        {"command": "open_door", "params": {}, "description": "Open the door."},
        {"command": "close_door", "params": {}, "description": "Close the door."},
        {"command": "run_cycle", "params": {}, "description": "Run the machining program on the part in the fixture. Door must be shut."}
      ],
      "limits": [
        {"key": "cnc.door", "min": 0.0, "max": 1.0, "unit": "state"},
        {"key": "cnc.A1.volume", "min": 0.0, "max": 1.0, "unit": "parts"}
      ]
    }
  ]
}
```
:::

The full answer lists all nine instruments. The [instrument reference](/reference/instruments/), [cobot cell](/reference/cobot-cell/) and [pipette robot cell](/reference/pipette-cell/) pages are generated from it.

## Fields

| Field | What it is |
|---|---|
| `id` | The instrument's name in keys and writes, like `cnc` |
| `type` | What kind of instrument it is, like `cnc_mill` |
| `reads[]` | Keys you can [read](/api/read/), each with a `unit` and a `description` |
| `writes[]` | Commands you can [write](/api/write/), each with its `params` |
| `limits[]` | Ranges the lab enforces. A command that would leave one is refused with `LIMIT`. |

A parameter is described by its `type`, plus `min`, `max` and `unit` for numbers, or `in` for slots and wells, listing the instruments it can name:

```json
{"command": "pick", "params": {"slot": {"type": "well", "in": ["feeder", "outbin"]}}}
```

## Key ranges

A key with braces stands for one key per slot or well. `feeder.{A1:A4}.volume` means `feeder.A1.volume`, `feeder.A2.volume`, `feeder.A3.volume` and `feeder.A4.volume`, and `plate.{A1:H12}.volume` means all 96 wells.
