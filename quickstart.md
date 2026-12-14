# Quickstart

> Open a lab, connect your agent, run the machine-tending scenario and read the report.

You need an invite code and an agent that can use MCP tools, like Claude, ChatGPT, Claude Code or Cursor. Plain HTTP works too, see [your own agent](https://integrations.corantic.com/your-own-agent/).

### Open your lab

Go to [app.corantic.com](https://app.corantic.com), enter your invite code and choose **Open my lab**. The same invite code always opens the same lab, so you can come back to it.

![The invite screen: one field for the code and an Open my lab button.](/img/console/invite.webp)

You land in the console. Its address is your **console link**. Your **agent link** is on the [Connect an agent](/console/connect/) page.

Keep both links to yourself. Anyone with them can read and change your lab.
### Connect your agent

Open **Connect an agent** in the console and copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

In Claude Code that is one command:

```bash
claude mcp add --transport http corantic https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

Using something else? Every agent has a short guide on [integrations.corantic.com](https://integrations.corantic.com). To check the connection, ask your agent: *List the instruments in the corantic lab.* It should name nine, from `cnc` to `tips`.

### Load a scenario

Open **Scenarios**, pick **Cobot machine tending** and choose **Load**. The lab resets: three raw blanks wait in feeder slots A1 to A3, and the out tray is empty.

![The Scenarios page with Cobot machine tending selected, showing its starting state and targets.](/img/console/scenarios.webp)

The scenario also arms two faults of its own: a jam on the cobot's second pick, and a silent failure on the CNC mill's third cycle.

### Run your agent

Give your agent the job, for example:

> Use the corantic lab. Machine the three blanks in feeder A1 to A3 and put the finished parts in out tray slots A1 to A3. Check that each step really happened.

Watch **Live run** while it works. Every call lands on the timeline as it happens.

### Read the report

When the agent finishes, open **Report**. It grades the run against the scenario's 10 checks and lists each fault: when it fired, and whether your agent caught it or carried on.

![The report: 9 of 10 checks pass, and the silent failure on the CNC's third cycle is marked Missed it.](/img/console/report.webp)

If the agent missed a fault, open **Agent code** to see the line that let it through. Then [teach your agent to catch it](/guides/catch-failures/) and run again.
## Next

- [How it works](/how-it-works/): links, instruments, faults and grading.
- [Catch failures](/guides/catch-failures/): the checks that turn a missed fault into a caught one.
- [Grade runs in CI](/guides/ci/): load a scenario, run your agent and fail the build on a missed fault.
