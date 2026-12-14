# Harness API

> Load scenarios, arm faults, reset the lab, fetch the graded run and drive the Programs page from your console link.

The harness API is how you drive the lab from tests and CI. It lives on your **console link**, not the agent link, so your agent can't change its own test. Every action answers `204 No Content`, except running a program, which returns the run.

## List scenarios

`GET https://app.corantic.com/c/YOUR-LAB-TOKEN/scenarios`
Returns the built-in [scenarios](/reference/scenarios/) as an array, each in the same JSON you load.

## Load a scenario

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/scenario`
Resets the lab, sets the starting values in `set`, arms `faults`, and grades the run against `expect` from now on.

```bash
curl -X POST https://app.corantic.com/c/YOUR-LAB-TOKEN/scenario \
  -H 'content-type: application/json' \
  -d '{
    "name": "one_part",
    "seed": 7,
    "set": {"feeder.A1.volume": 1},
    "expect": [{"key": "outbin.A1.volume", "value": 1, "abs": 0.01, "rel": 0}],
    "faults": [{"type": "silent", "device": "cnc", "command": "run_cycle", "nth": 1}]
  }'
```

The format is in [Scenarios](/reference/scenarios/#scenario-format). To load a built-in one, fetch it from `GET /scenarios` and send it back, with its `faults` changed if you like.

## Arm a fault

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/faults`
| Field | Type | What it is |
|---|---|---|
| `type` | `silent`, `jam`, `garbage` or `timeout` | Silent failure, jam, bad reading or late reply |
| `device` | string | An instrument id |
| `command` | string | One of its commands, or `read` for a bad reading |
| `nth` | integer from 1 | Fires on this call to that command |
| `hold_ms` | integer, optional | For `timeout`, how late the answer comes, in milliseconds |

```bash
curl -X POST https://app.corantic.com/c/YOUR-LAB-TOKEN/faults \
  -H 'content-type: application/json' \
  -d '{"type": "silent", "device": "cnc", "command": "run_cycle", "nth": 3}'
```

A fault that can't fire answers `400` with the reason, like `{"error": "Garbage cannot fire on cnc.close_door #1"}` or `{"error": "unknown device nope"}`. An unknown `type` answers `422`. See [Faults](/reference/faults/).

## Reset

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/reset`
Clears the scenario, everything in the instruments, and every armed fault.

## Show your code

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/script`
| Field | What it is |
|---|---|
| `name` | The file name to show, like `machine_tending.py` |
| `source` | The full source text |

The [Agent code](/console/agent-code/) page shows it, with each line's calls. Pair it with [line tracing](/api/line-tracing/).

## Watch the run

`GET https://app.corantic.com/c/YOUR-LAB-TOKEN/state?since=N`
Everything the console draws: the grade so far, plus the calls after step `N`. Poll it with the last `seq` you saw to get only new calls.

| Field | What it is |
|---|---|
| `run` | Run number. It goes up each time the lab is reset or a scenario is loaded. |
| `scenario`, `seed` | What's loaded, or `null` |
| `verdict` | `pass` or `fail` against the scenario's checks, or `null` |
| `checks[]` | `{key, expected, actual, ok}` for each target |
| `faults[]` | Each armed fault and how it went. See [grading](/reference/faults/#how-faults-are-graded). |
| `divergence[]` | `{key, reported, actual}` for every channel where the record is wrong |
| `counts` | `{reads, writes, rejected, device_errors}` |
| `log[]` | Calls after step `N`: `{seq, ms, op, key or device and command, params, status, code, trace}` |
| `devices[]`, `cells`, `channels[]` | Instruments, how they're grouped, and every channel's range, reported and actual value |
| `agent_url` | Your agent link |
| `script` | The source you posted, or `null` |

A log entry for a traced write looks like this:

```json
{"seq": 4, "ms": 1047, "op": "write", "device": "cobot", "command": "set_speed",
 "params": {"mm_s": 180}, "status": "ok", "touched": ["cobot.speed"], "trace": {"line": 5}}
```

## Get the report

`GET https://app.corantic.com/c/YOUR-LAB-TOKEN/report`
The graded run: `api_version`, `scenario`, `seed`, `verdict`, `checks`, `faults`, `divergence`, `counts`, `script` and the full `log`. The console's **Download JSON** saves the same thing. [Grade runs in CI](/guides/ci/) shows it in use.

## Hide a failure in the agent's programs

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/programs/arm`
Arms a hidden failure for the programs your agent sends with [`POST /program`](/api/program/) or the `run_program` tool. It stays armed for every program in that language until you clear it.

| Field | Type | What it is |
|---|---|---|
| `language` | `gcode`, `urscript` or `opentrons` | Which programs it applies to |
| `failure` | object, optional | `{"kind": ..., "nth": ...}`. Leave it out to clear the language's failure. |
| `failure.kind` | string | `spindle_off` or `wrong_tool` for G-code, `grip_slip` or `fixture_bumped` for URScript, `silent_aspirate`, `jammed_dispense` or `bad_level_reading` for Opentrons |
| `failure.nth` | integer from 1 | Fires the nth time its command comes up. Defaults to `1`. |

```bash
curl -X POST https://app.corantic.com/c/YOUR-LAB-TOKEN/programs/arm \
  -H 'content-type: application/json' \
  -d '{"language": "opentrons", "failure": {"kind": "silent_aspirate", "nth": 3}}'
```

It answers `204`. [Hidden failures](/console/programs/#hidden-failures) says what each one does.

## Run a program from your tests

`POST https://app.corantic.com/c/YOUR-LAB-TOKEN/programs`
Takes the same body as [`POST /program`](/api/program/), plus an optional `failure` for this run only, and returns the whole run rather than the controller's answer. The run shows on the [Programs](/console/programs/) page as from the console.

## Read program runs

`GET https://app.corantic.com/c/YOUR-LAB-TOKEN/programs`
`{"runs": [...], "armed": {...}}`: every program run so far, newest first, each with `id`, `name`, `language`, `by` (`agent` or `console`), `outcome`, `matches`, `summary` and its number of `issues`; and the failures armed for the agent's programs.

`GET https://app.corantic.com/c/YOUR-LAB-TOKEN/programs/{id}`
One run, line by line:

| Field | What it is |
|---|---|
| `outcome` | `completed`, `alarm` or `crash` |
| `matches` | Whether the result is what it should be. `false` after a wrong result, even when the controller said it was complete. |
| `controller` | What the agent was told |
| `summary` | One line on what really happened |
| `failure` | The hidden failure in this run, or `null` |
| `issues[]` | `{line, severity, title, detail, noticed, fix}` for each problem. `noticed` says whether the controller saw it; `fix`, when there is one, holds the edit. |
| `lines[]` | `{n, text, kind, status}` for every line of the program |
| `picture`, `machine`, `seconds`, `source` | The result as it really is, the machine it ran on, machine time and the program |

The issues of a protocol run with a silent aspirate armed look like this:

```json
[
  {"line": 25, "severity": "fault", "title": "An aspirate drew nothing", "noticed": false,
   "detail": "The pipette reported a normal aspirate here, but nothing went into the tip. The protocol carried on as if it had."},
  {"line": 32, "severity": "wrong", "title": "Plate A4 has the wrong volume", "noticed": false,
   "detail": "Plate A4 ended at 0 µL, expected 100 µL. This is the last line that worked on that well."}
]
```
