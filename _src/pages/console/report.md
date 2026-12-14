---
title: Report
nav_title: Report
description: The run graded against the scenario's targets, every fault and whether your agent caught it, and where the record is wrong.
---

**Report** grades the run against the loaded scenario, live, as the agent works. It has three parts.

![Report: 9 of 10 checks pass. outbin.A3.concentration fails. The silent failure on cnc run_cycle fired at step 22 on line 12 and was missed.](/img/console/report.webp)

## Checks

One row per target in the scenario: the key, the expected value, what is really there now, the tolerance, and **Pass** or **Fail**. A strip at the top counts how many pass. The run passes when all of them do.

## Faults

Every armed fault: its kind and the call it targets, the step and line where it fired, and what the agent did. **Missed it** means the agent carried on as if nothing had happened. The note under it says where the agent stopped looking, like *Nothing after line 12 looked in time.* **Arm another** goes to [Faults](/console/faults/).

## Where the record is wrong

Every channel where an instrument's record disagrees with the lab, with both values. When it is empty, the instruments agree with the lab everywhere.

## Download

**Download JSON** saves the full report: verdict, checks, faults, divergence, call counts and the complete call log. It is the same as [`GET report`](/api/harness/#get-the-report).
