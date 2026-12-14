---
title: Programs
nav_title: Programs
description: Run a machine's whole program, G-code, URScript or an Opentrons protocol, on a simulated machine, with every problem pinned to its line.
---

The Programs page takes a whole program file instead of one command at a time: G-code for a CNC mill, URScript for a UR cobot, or an Opentrons protocol. Every line runs on a simulated machine and gets a status and a note on what it did. Every problem is pinned to the line that caused it, and where the fix is clear, **Apply fix** edits the file and runs it again.

![An Opentrons serial dilution that ran to the end with a silent aspirate hidden in it: the controller says the protocol is complete, while Problems pins the empty aspirate to line 25 and the wrong wells to line 32.](/img/console/programs.webp)

## Run a program

1. Paste a program into the box, drop a file on it, choose **Open a file**, or pick one from **Load an example**.
2. Check **File name**: its extension picks the language, `.nc`, `.ngc`, `.gcode` or `.tap` for G-code, `.script` for URScript and `.py` for an Opentrons protocol. To choose it yourself, use **Language**.
3. To hide a failure in this run, pick it in **Hidden failure**, and in **Which time** the occurrence it fires on. `1` is the first.
4. Choose **Run**, or press Ctrl+Enter.

The result shows below the form, and the run joins **Recent runs**, next to the runs your agent made.

## The machines

| Language | Files | Runs on | Catches |
|---|---|---|---|
| G-code | `.nc` `.ngc` `.gcode` `.tap` | A 3-axis mill with a 100 x 60 x 20 mm aluminium block in a vise, and three tools: T1 6 mm end mill, T2 3 mm drill, T3 10 mm end mill | Unknown codes, no feed rate, rapids into the part, cutting with the spindle off or reversed, inch and mm mix-ups past the travel, missing or stale tool length offsets, cutting into the vise, plunging too fast, passes deeper than the tool, and a program that never ends |
| URScript | `.script` | A UR5e with its real kinematics: a part on a feeder, a fixture to seat it in, and a camera post between them | Unknown functions (with the nearest name), poses out of reach, singularities, hitting the post or the table, closing the gripper on air, and letting go off the seat or from a height |
| Opentrons | `.py` | Your lab's own pipette, plate, reservoir and tips | Opentrons' rules (tips, volumes, the Flex's trash bin, slots, `apiLevel`), unknown labware (with the nearest name), and every well that ends wrong, pinned to the last line that worked on it |

## What a run shows

- **The verdict:** it ran clean, ran with a wrong result, was stopped by an alarm, or crashed, with a one-line summary.
- **What the agent would be told:** the controller's answer, which is all an agent gets back. A hidden failure leaves it exactly as a clean run would.
- **Problems:** each with its line. *The controller saw this* marks what a real controller reports; *Hidden from the controller* marks what only Corantic knows.
- **Picture:** the result as it really is, like the block from above after G-code, or the plate after a protocol.
- **Every line:** the whole program, each line with its status.

## Apply a fix

When the fix for a problem is clear, the run shows the corrected line and an **Apply fix** button. It edits the program and runs it again with the same hidden failure, so the next problem can surface.

![An agent's protocol stopped at line 12 by a labware name that doesn't exist. Corantic suggests corning_96_wellplate_360ul_flat, shows the corrected line and offers Apply fix.](/img/console/programs-fix.webp)

## Hidden failures

| Language | Failure | What happens |
|---|---|---|
| G-code | Spindle off | The spindle doesn't start at that `M3`, though the controller says it's turning. |
| G-code | Wrong tool | That tool change loads the next tool in the carousel, though the controller shows the one asked for. |
| URScript | Grip slip | The part slips out of the gripper on the move after that grasp. The controller sees nothing. |
| URScript | Fixture bumped | The fixture sits 6 mm off where the program expects it, so the part lands off its seat. |
| Opentrons | Silent aspirate | That aspirate reports success but draws nothing, like a tip that never sealed. |
| Opentrons | Jammed dispense | That dispense jams: the pipette raises an overpressure error and stops the run. |
| Opentrons | Bad level reading | That liquid level reading on the plate comes back wrong. |

## Opentrons protocols

- Every protocol runs on a fresh lab loaded with the [serial dilution scenario](/reference/scenarios/), so it replaces whatever your lab was running. Its calls appear in [Live run](/console/live-run/) and [Agent code](/console/agent-code/), each tagged with its line.
- Protocols never run in a real Python, and the `opentrons` package isn't involved. Corantic interprets the Python that protocols use and checks Opentrons' rules itself. A protocol can reach its own names, a few plain builtins (`len`, `range`, `zip`, `math` and strings) and the Opentrons API.
- Runs stop after 3 million steps or 10 seconds.
- Not supported yet: modules, multi-channel pipettes, and `try`, classes or `with` in a protocol.

To run one protocol against many failures at once, use a [fault campaign](/guides/campaigns/).

## The agent's next program

Agents send programs with the [`run_program` tool](/api/mcp/#run_program) or [`POST /program`](/api/program/) and get back only the controller's answer. Their runs land in **Recent runs**, marked *By the agent*.

Under **The agent's next program**, pick a hidden failure for each language. It fires the first time its command comes up in the agent's program, and stays armed for the agent's runs in that language until you set it back to **None**. Your tests can do the same through the [harness API](/api/harness/#hide-a-failure-in-the-agents-programs).
