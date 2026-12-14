# Run a program

> Send a whole machine program, G-code, URScript or an Opentrons protocol, and get back only what its controller would say.

`POST https://app.corantic.com/a/YOUR-LAB-TOKEN/program`
Runs a whole program file on a simulated machine, the way an agent hands a file to a real controller. The answer is only what that controller would say. What really happened, line by line, is on the console's [Programs](/console/programs/) page.

| Body field | Type | What it is |
|---|---|---|
| `source` | string, required | The whole program file |
| `name` | string | The file name, like `serial_dilution.py`. Its extension picks the language: `.nc`, `.ngc`, `.gcode` or `.tap` for G-code, `.script` for URScript, `.py` for an Opentrons protocol. |
| `language` | string | `gcode`, `urscript` or `opentrons`, when the name doesn't say |

With no known extension and no `language`, Corantic reads the source: `from opentrons`, `import opentrons` or `def run(` make it an Opentrons protocol, `movej(`, `movel(` or `set_digital_out(` make it URScript, and anything else is G-code.

```bash title="Request"
jq -n --rawfile source serial_dilution.py '{name: "serial_dilution.py", source: $source}' |
  curl -X POST https://app.corantic.com/a/YOUR-LAB-TOKEN/program -H 'content-type: application/json' -d @-
```
```python title="Python"
import os, pathlib, requests

AGENT = os.environ["CORANTIC_AGENT"]   # https://app.corantic.com/a/...
source = pathlib.Path("serial_dilution.py").read_text()
answer = requests.post(f"{AGENT}/program", json={"name": "serial_dilution.py", "source": source}).json()
print(answer["status"], answer["line"], answer["message"])
```
```json title="Completed"
{"line": null, "message": "Protocol complete in 5 min 28 s.", "seconds": 328.0, "status": "completed"}
```
```json title="Stopped"
{"line": 12, "message": "Protocol failed at line 12: Unable to find a labware definition for \"corning_96_wellplate_360ul\"", "seconds": 0.0, "status": "stopped"}
```
## The answer

| Field | What it is |
|---|---|
| `status` | `completed` if the program ran to the end, `stopped` if the controller stopped it or the machine crashed |
| `line` | The line it stopped at, or `null` |
| `message` | The controller's answer, word for word |
| `seconds` | How long the machine took, in machine time rather than how long the request took |

`completed` only means the controller didn't stop the program. With a [hidden failure](/console/programs/#hidden-failures) armed, like a silent aspirate, the answer is the same `completed` a clean run gets, just as a real robot would report it. Whether the result is right is for your agent to check, the way it would on real hardware. See [catch failures](/guides/catch-failures/).

## Opentrons protocols

An Opentrons protocol runs on your lab's own instruments, from a fresh lab loaded with the [serial dilution scenario](/reference/scenarios/). It replaces whatever the lab was running, and its calls show in [Live run](/console/live-run/) and [Agent code](/console/agent-code/), each tagged with the protocol line that made it. The protocol needs the Python API's `run(protocol)` entry point. Modules, multi-channel pipettes, and `try`, classes or `with` aren't supported yet.

Every run stops after 3 million steps or 10 seconds, whatever the language.

## What the machines hold

`GET https://app.corantic.com/a/YOUR-LAB-TOKEN/program`
Returns the same definition the MCP server's [`run_program` tool](/api/mcp/#run_program) carries. Its description tells an agent what each machine holds: the mill's block, work zero, tools, travel and spindle speed; the cobot's feeder and fixture poses, units and gripper I/O; and the entry point Opentrons protocols use.

## Errors

| Status | When |
|---|---|
| `400` | The run couldn't start. The body is `{"error": "..."}`, saying why. |
| `422` | The body has no `source`, or isn't the shape above. The answer is a line of plain text. |

A program that stops on its own isn't an error: it's a `200` with `status: "stopped"`.
