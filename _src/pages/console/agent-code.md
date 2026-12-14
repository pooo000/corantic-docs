---
title: Agent code
nav_title: Agent code
description: Your agent's script with every line's calls, and the line where a fault got through.
---

**Agent code** shows the script your agent ran, with a count of calls next to each line that sent any. The line where a fault fired is highlighted, like *Silent failure fired here*.

![Agent code: machine_tending.py, 18 lines. Line 12, cnc.run_cycle(), sent 3 calls and is where the silent failure fired.](/img/console/code.webp)

Choose a line to list the calls it sent, with each result. A loop's line shows one call per pass, so you can see which pass went wrong.

## Getting your code here

The page needs two things from your agent:

1. **The line of each call.** Send it in the `x-corantic-line` header with every write. See [line tracing](/api/line-tracing/).
2. **The source.** Post it once per run with [`POST script`](/api/harness/#show-your-code) on your console link: `{"name": "machine_tending.py", "source": "..."}`.

Agents that only talk over MCP, like a chat assistant, have no script to show, so this page stays empty for their runs. The [Agent calls](/console/agent-calls/) page still has every call.
