# API overview

> Two base URLs, JSON in and out, and a secret token in the path instead of an API key.

Corantic has two APIs, one on each of your lab's links.

| API | Base URL | Who uses it |
|---|---|---|
| Device API, and MCP | `https://app.corantic.com/a/YOUR-LAB-TOKEN` | Your agent |
| Harness API | `https://app.corantic.com/c/YOUR-LAB-TOKEN` | You, your tests and CI |

Your lab's links come from opening it at [app.corantic.com](https://app.corantic.com) with your invite code. Throughout these docs, `YOUR-LAB-TOKEN` stands for the token in them.

## Endpoints

| Method | Path | On | Does |
|---|---|---|---|
| `GET` | [`/devices`](/api/devices/) | agent link | List instruments, their keys, commands and limits |
| `POST` | [`/read`](/api/read/) | agent link | Read one key |
| `POST` | [`/write`](/api/write/) | agent link | Send a command |
| `POST` | [`/program`](/api/program/) | agent link | Run a whole program and get the controller's answer |
| `POST` | [`/rpc`](/api/mcp/) | agent link | MCP server with `list_devices`, `read`, `write` and `run_program` |
| `GET` | [`/state?since=N`](/api/harness/#watch-the-run) | console link | The live run: grade, faults, channels, and calls after step N |
| `GET` | [`/report`](/api/harness/#get-the-report) | console link | The graded run |
| `GET` | [`/scenarios`](/api/harness/#list-scenarios) | console link | Built-in scenarios |
| `POST` | [`/scenario`](/api/harness/#load-a-scenario) | console link | Load a scenario |
| `POST` | [`/faults`](/api/harness/#arm-a-fault) | console link | Arm a fault |
| `POST` | [`/reset`](/api/harness/#reset) | console link | Clear the lab |
| `POST` | [`/script`](/api/harness/#show-your-code) | console link | Show your agent's source in the console |
| `POST` | [`/programs/arm`](/api/harness/#hide-a-failure-in-the-agents-programs) | console link | Hide a failure in the agent's programs |
| `POST` | [`/programs`](/api/harness/#run-a-program-from-your-tests) | console link | Run a program and get the whole run |
| `GET` | [`/programs`](/api/harness/#read-program-runs) | console link | Every program run, and what's armed |

## Authentication

There are no API keys or auth headers. The token in the path is the credential, so anyone with a link can use it. Keep links out of code you share, logs and screenshots, and load them from secrets or environment variables.

## Requests and responses

- Send JSON with `content-type: application/json`. Responses are JSON, except `204 No Content` from harness actions and a plain-text `422` when the body has the wrong shape.
- Send a `User-Agent`. Corantic's edge rejects Python's built-in `urllib` default with `403`. `requests`, `httpx`, Node, Go and curl all work as they are.
- The harness API reports its version in `api_version`, currently `corantic/0.1 (mhs-style)`.

## Status codes

| Code | Means |
|---|---|
| `200` | Done. For a write, the instrument accepted the command. |
| `204` | Done, nothing to return (harness actions). |
| `400` | The lab refused the request. Nothing changed. See [errors](/api/errors/). |
| `403` | Blocked at the edge, usually a missing or blocked `User-Agent`. |
| `404` | No such path on this link, like asking the agent link for the report. |
| `405` | Wrong method, like `GET /rpc`. |
| `422` | The JSON doesn't have the shape this endpoint takes. |
| `503` | A fault fired: the instrument failed. See [errors](/api/errors/). |
