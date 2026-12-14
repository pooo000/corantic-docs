---
title: Faults
nav_title: Faults
description: Make an instrument misbehave on purpose, on the call you choose, then see whether your agent notices.
---

**Faults** arms a failure on one call to one instrument. It fires the nth time your agent sends that command, and stays armed until the lab is reset or a scenario is loaded.

![Faults: the Arm a fault form, and this run's silent failure on the CNC's third run_cycle, marked Missed.](/img/console/faults.webp)

## Arm a fault

1. Pick the kind:
   - **Silent failure**: says ok, nothing physically happens.
   - **Jam**: errors, then refuses commands until the instrument is reset.
   - **Bad reading**: one value comes back out of range.
   - **Late reply**: acts, then answers late.
2. Pick the **Device** and **Command**. For a bad reading, the command is `read`.
3. Set **On call number**: `1` for the first time the agent sends that command, `3` for the third.
4. For a late reply, set the **Reply delay** in milliseconds.
5. Choose **Arm fault**.

The lab refuses a fault that can't fire on that call, like a bad reading on `close_door` (bad readings fire on reads), and says why.

## This run

The right side lists every armed fault and what happened: when it fired, and whether the agent caught it or carried on. [Faults](/reference/faults/) in the reference explains each kind and how it's graded.
