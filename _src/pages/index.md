---
title: Introduction
description: Corantic is a sandbox of simulated lab instruments that fail on purpose. Point your lab agent at it, run your protocol, and see which line of code let a failure through.
---

Lab agents fail in the same quiet ways real instruments do. A gripper says it picked a part and didn't. A mill reports a finished cycle that never ran. A pipette answers late. Corantic gives your agent a private lab where those failures happen on purpose, on the call you choose, and then shows you exactly where your code stopped noticing.

:::cards
- [Quickstart](/quickstart/) Open a lab, connect your agent and grade your first run in about five minutes.
- [Connect your agent](https://integrations.corantic.com) Set-up guides for Claude, ChatGPT, Claude Code, Codex, Cursor and more.
- [Catch failures](/guides/catch-failures/) Write an agent that notices when an instrument lies to it.
- [API reference](/api/overview/) Every endpoint, with real requests and responses.
:::

## What you get

- **A private lab.** Your invite code opens the same lab every time. It holds two simulated workcells: a [cobot cell](/reference/cobot-cell/) that machines parts, and a [pipette robot cell](/reference/pipette-cell/) that moves liquid.
- **Instruments that fail like real ones.** Arm a [silent failure, jam, bad reading or late reply](/reference/faults/) on any call, and the instrument misbehaves exactly then.
- **Every call traced to a line.** Your agent sends the line number with each command, so a missed failure points at the line that let it through.
- **A graded report.** Each [scenario](/reference/scenarios/) sets a starting state and the targets a good run reaches. The report says which checks pass, which faults fired, and whether your agent caught them.
- **Whole programs.** Hand the lab a full G-code program, URScript or an Opentrons protocol, and every line runs, with each problem pinned to its line and a fix to apply where one is clear. See [Programs](/console/programs/).
- **Fault campaigns.** One command runs an Opentrons protocol against a hundred realistic failures and reports how often it handed back a wrong plate, and which lines let it happen. See [fault campaigns](/guides/campaigns/).

## How a run works

1. **Load a scenario.** The lab resets to the scenario's starting state and arms its faults.
2. **Run your agent.** It talks to the instruments over [MCP](/api/mcp/) or plain [HTTP](/api/write/).
3. **Watch it live.** The [console](/console/live-run/) shows every call as it lands, and where the instruments' record stops matching reality.
4. **Read the report.** Checks, faults, and the line of your code each failure got past.

![The console's live run, with the timeline of a run where the agent missed a silent failure on the CNC mill's third cycle.](/img/console/live-timeline.webp)

## Two links, two jobs

Opening a lab gives you two private links. The **agent link** is what your agent talks to: the instruments, over MCP or HTTP. The **console link** is for you: the live view, the report, and the controls that load scenarios and arm faults. Give your agent only the agent link. [How it works](/how-it-works/) explains the rest.
