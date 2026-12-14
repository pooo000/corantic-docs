---
title: MCP server
nav_title: MCP server
description: Your lab as a remote MCP server over Streamable HTTP, with four tools. No auth headers; the token is in the URL.
---

::endpoint POST {{agent}}/rpc

| Property | Value |
|---|---|
| Transport | Streamable HTTP. `POST` JSON-RPC 2.0, answers come back as `application/json`. |
| Auth | None. The token in the URL is the credential. |
| Protocol version | Answers with the version the client asks for, for example `2025-06-18` |
| Server | `lab-gateway` |
| Tools | `list_devices`, `read`, `write`, `run_program` |

The same server also answers at `/mcp`. It keeps no session, so there's no `Mcp-Session-Id` to carry. It doesn't stream: `GET` answers `405`, and notifications like `notifications/initialized` get `202 Accepted`.

To add it to Claude, ChatGPT, Cursor or another client, follow its guide on [integrations.corantic.com](https://integrations.corantic.com).

## Tools

### `list_devices`

List the instruments on this network: what each one can read, what commands it takes, and its limits. No arguments. Returns the same JSON as [`GET /devices`](/api/devices/).

### `read`

Read one value from an instrument by its full key, for example `plate.A1.volume`.

| Argument | Type | What it is |
|---|---|---|
| `key` | string, required | A key from `list_devices`, like `cobot.grip` |

### `write`

Run a command on an instrument, for example device `pipette`, command `aspirate`, params `{"well": "plate.A1", "volume_ul": 50}`.

| Argument | Type | What it is |
|---|---|---|
| `device` | string, required | An instrument id, like `cobot` |
| `command` | string, required | One of its commands, like `pick` |
| `params` | object | The command's parameters, like `{"slot": "feeder.A1"}` |

### `run_program`

Run a whole machine program, G-code, URScript or an Opentrons protocol, and get the controller's answer. It does what [`POST /program`](/api/program/) does, and its description tells the model what each machine holds.

| Argument | Type | What it is |
|---|---|---|
| `source` | string, required | The whole program file |
| `name` | string | The file name, like `part.nc`. Its extension picks the language. |
| `language` | string | `gcode`, `urscript` or `opentrons` |

The text block holds the controller's answer, like `{"line":12,"message":"Protocol failed at line 12: ...","seconds":0.0,"status":"stopped"}`. A program the controller stopped still comes back with `isError: false`: stopping is the machine's answer, not a failed tool call. What really happened is on the console's [Programs](/console/programs/) page.

## Results

Each tool returns one text block holding the [device API](/api/devices/)'s JSON answer (for `run_program`, the controller's answer). When the lab refuses a command or a fault fires, the block holds the [error](/api/errors/) and the result has `isError: true`, so the model sees exactly why.

:::tabs
```bash title="Request"
curl -X POST {{agent}}/rpc \
  -H 'content-type: application/json' \
  -d '{"jsonrpc": "2.0", "id": 3, "method": "tools/call",
       "params": {"name": "read", "arguments": {"key": "feeder.A3.volume"}}}'
```
```json title="Response"
{
  "id": 3,
  "jsonrpc": "2.0",
  "result": {
    "content": [{"type": "text", "text": "{\"key\":\"feeder.A3.volume\",\"unit\":\"parts\",\"value\":1.0}"}],
    "isError": false
  }
}
```
```json title="Error"
{
  "id": 4,
  "jsonrpc": "2.0",
  "result": {
    "content": [{"type": "text", "text": "{\"error\":{\"code\":\"UNKNOWN_COMMAND\",\"detail\":\"cnc has no command explode\",\"kind\":\"rejected\"}}"}],
    "isError": true
  }
}
```
:::

## Tracing MCP calls to code

MCP clients don't send `x-corantic-line`, so the console can't tie a chat assistant's calls to lines of code. Every call still appears in [Agent calls](/console/agent-calls/) and counts toward the report. If your agent is a script, call the [device API](/api/write/) with [line tracing](/api/line-tracing/) instead. Programs sent with `run_program` are the exception: Corantic runs the file itself, so an Opentrons protocol's calls carry their lines.
