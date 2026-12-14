# How it works

> The lab, its two links, instruments that report one thing and do another, faults, line tracing and grading.

## The lab

Each invite code opens one private lab, and the same code opens the same lab every time. A lab holds two simulated workcells:

| Cell | Instruments | What it does |
|---|---|---|
| [Cobot cell](/reference/cobot-cell/) | `cnc`, `cobot`, `feeder`, `outbin` | A cobot loads raw blanks into a CNC mill and moves finished parts to a tray. |
| [Pipette robot cell](/reference/pipette-cell/) | `pipette`, `plate`, `reader`, `reservoir`, `tips` | A pipette moves liquid between a reservoir and a 96-well plate. |

Nothing in your lab is shared with anyone else's. **Reset lab** in the console, or [`POST reset`](/api/harness/#reset), clears it back to empty.

## Two links

Opening a lab gives you two links with the same secret token in them:

| Link | Looks like | For |
|---|---|---|
| Agent link | `https://app.corantic.com/a/YOUR-LAB-TOKEN` | Your agent. The instruments, over [MCP](/api/mcp/) or [HTTP](/api/devices/). |
| Console link | `https://app.corantic.com/c/YOUR-LAB-TOKEN` | You. The [console](/console/live-run/), and the [harness API](/api/harness/) for loading scenarios, arming faults and fetching reports. |

The agent link can't reach the console's controls: a request for the report on the agent link answers `404`. So an agent can't peek at the faults you armed or grade itself.

The token is the only key. There are no passwords or headers, so treat both links like passwords and keep them out of shared code, screenshots and logs.
## Instruments, channels and sensors

Every instrument exposes **channels** you read by key, like `feeder.A1.volume` (parts in feeder slot A1) or `plate.B3.volume` (microlitres in a well), and **commands** you send it, like `cobot.pick` or `pipette.aspirate`. [`GET /devices`](/api/devices/) lists them all, with units and limits.

Each channel has two sides: what the instrument **reports**, and what is **really there**. Normally they agree. A fault makes them disagree, the same way a real instrument's record drifts from the bench when a step silently fails.

Some keys are **sensors**: an overhead camera (`feeder.A1.seen`), a vacuum sensor on the gripper (`cobot.grip`), a touch probe (`cnc.A1.probe`), a gauge (`outbin.A1.gauge`), a liquid level sensor (`plate.A1.level`). Sensors read what is really there. Reading the right one after a command is how an agent catches a failure. [Catch failures](/guides/catch-failures/) shows how.

## Reads and writes

Your agent does two things: it **reads** one key, or it **writes** a command with parameters.

- A read answers `{"key", "unit", "value"}`.
- A write answers `{"result": "ok"}` when the instrument accepts it.
- A write the lab refuses, because it would break a limit or a rule (like loading the mill with its door shut, or picking while the gripper already holds a part), answers `400` with `"kind": "rejected"`. Nothing moved.
- A write that hits a fault, like a jam, answers `503` with `"kind": "fault"`. The instrument is now in an error state until your agent recovers it.

[Errors](/api/errors/) lists every code.

## Whole programs

An agent can also hand over a whole program instead of one call at a time: G-code for a CNC mill, URScript for a UR cobot, or an Opentrons protocol. Corantic runs every line on a simulated machine and answers the way that machine's controller would, so a silent failure still reads as complete. The console's [Programs](/console/programs/) page shows what really happened, with each problem pinned to its line. An Opentrons protocol runs on your lab's own pipette, plate, reservoir and tips, so its calls appear in the live run too. To run one protocol against many failures at once, use a [fault campaign](/guides/campaigns/).

## Scenarios

A [scenario](/reference/scenarios/) is a starting state, the targets a good run reaches, and the faults to arm. Loading one resets the lab, sets the starting values and arms its faults. Corantic ships two: **cobot machine tending** and **serial dilution**. You can load your own JSON through the [harness API](/api/harness/#load-a-scenario).

## Faults

A fault makes one instrument misbehave on one call: the nth time your agent sends that command.

| Fault | What your agent sees | What really happens |
|---|---|---|
| Silent failure | `ok` | Nothing. The instrument's record says it happened anyway. |
| Jam | A `503` error | The instrument stops and refuses commands until it is reset. |
| Bad reading | One out-of-range value | Nothing changes; the reading is wrong. |
| Late reply | `ok`, seconds late | The command works, but the answer is delayed. |

Faults last until the lab is reset or a scenario is loaded. [Faults](/reference/faults/) has the details.

## Line tracing

With each write, your agent can send the line of its own code that made the call, in an `x-corantic-line` header. The console then ties every call to a line, and the report can say *nothing after line 12 looked in time*. Post your script's source with [`POST script`](/api/harness/#show-your-code) and the [Agent code](/console/agent-code/) page shows it with each line's calls. See [line tracing](/api/line-tracing/).

## Grading

The lab grades a run live, against the loaded scenario:

- **Checks.** Each target value with its tolerance, compared with what is really in the lab. The run passes when every check passes.
- **Faults.** For each fault: the step it fired on, whether your agent noticed (`detected`), whether it recovered, whether it made things worse, and the step and line where it caught the problem.
- **Divergence.** Every channel where the instruments' record and reality disagree.

You read the grade on the [Report](/console/report/) page or from [`GET report`](/api/harness/#get-the-report).
