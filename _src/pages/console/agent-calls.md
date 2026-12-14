---
title: Agent calls
nav_title: Agent calls
description: Every read and write your agent sent this run, in order, and what each one changed.
---

**Agent calls** lists every request your agent sent in the current run. Each row has its step number, the line of code that sent it (when your agent [traces lines](/api/line-tracing/)), the call, the result and the time into the run.

![Agent calls: step 22, cnc.run_cycle from line 12, is selected and marked Silent failure fired.](/img/console/calls.webp)

## Filter

The tabs narrow the list to **Writes**, **Reads**, **Refused** (calls the lab rejected, like a broken limit) or **Faults** (calls where a fault fired). The search box filters by well, command or key.

## Inspect a call

Select a row to see:

- **The agent's code that sent it**, with the line highlighted. **Whole script** opens it in [Agent code](/console/agent-code/).
- **The call and its answer**, and when it was sent.
- **What it changed in the record**: each channel the call touched, with what the instrument reported next to what is really there. When those differ, the console says so in plain words, like *The instrument said ok and did nothing. Its record now disagrees with the lab.*
