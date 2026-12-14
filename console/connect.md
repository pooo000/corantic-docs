# Connect an agent

> Three ways to point your agent at the lab instead of real instruments.

**Connect an agent** has everything your agent needs, filled in with your lab's own link. It only ever talks to the agent link; the console stays out of its reach.

![Connect an agent: a variable to swap, an MCP server command and config, and curl commands for calling the lab directly.](/img/console/connect.webp)

## Swap one variable

Agents written for the lab gateway's HTTP API read its address from `MHS_URL`. Point it at your lab:

```bash
export MHS_URL=https://app.corantic.com/a/YOUR-LAB-TOKEN
```

## Add it as an MCP server

MCP clients get three tools: `list_devices`, `read` and `write`. For Claude Code:

```bash
claude mcp add --transport http corantic https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

Clients configured with JSON take the same address:

```json
{
  "mcpServers": {
    "corantic": {
      "type": "http",
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

The JSON shape differs a little between clients. [integrations.corantic.com](https://integrations.corantic.com) has the exact steps for each one.

## Call it directly

Discover the devices, read a channel, send a command:

```bash
curl https://app.corantic.com/a/YOUR-LAB-TOKEN/devices
curl -X POST https://app.corantic.com/a/YOUR-LAB-TOKEN/read -H 'content-type: application/json' -d '{"key":"plate.A1.volume"}'
curl -X POST https://app.corantic.com/a/YOUR-LAB-TOKEN/write -H 'content-type: application/json' -d '{"device":"pipette","command":"pick_up_tip","params":{}}'
```

The [API reference](/api/overview/) covers every endpoint.
