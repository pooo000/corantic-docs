---
title: Live run
nav_title: Live run
description: Watch your agent's run as it happens, in three views, and see the moment the instruments' record stops matching the lab.
---

**Live run** is the console's home. The header names the loaded scenario and the run number, says how many checks pass right now, and counts the faults that fired and whether your agent caught them. The badge reads **Passing** or **Failing**: it is graded live, so it can read Failing early in a good run, before the agent has reached the targets.

**Reset lab** clears the scenario, every part and liquid, and every armed fault.

## Three views

Pick a view in [Settings](/console/settings/) under **Layout**. Each shows the same run.

### Timeline

One row per instrument, one mark per call, in order. Marks show commands, changes made by another machine, sensor reads, faults that fired, and calls where an instrument told the agent something false.

![Timeline view: the CNC mill's row has a fault mark on call 22, and a panel below explains it.](/img/console/live-timeline.webp)

Choose a mark to see what the agent got back, which line of its code sent the call, and where the record stopped matching reality. **Open in Agent calls** jumps to that call.

### Cell map

Both cells drawn as instruments with their slots. Switch between **What the agent was told**, **What really happened** and **Both**. An instrument whose record disagrees with the lab gets a tag, like *Lying since call 25*.

![Cell map view: the out tray is tagged Lying since call 25. Slot A3 was reported as a finished part but holds a raw one.](/img/console/live-cellmap.webp)

### Flow

Parts and liquid moving between instruments, with a table of what each instrument told the agent next to what it really holds.

![Flow view: arrows carry 3 parts from feeder to cobot to CNC mill to out tray; the out tray was told 3 finished parts but really holds 2 finished and 1 raw.](/img/console/live-flow.webp)

## Latest calls

Under every view, the newest calls: step, the line of code that sent it, the call, and the result. A call where a fault fired is marked, like **Silent failure fired**.

The bottom of the sidebar always shows the loaded scenario, its run and call count, and your agent link with a copy button.
