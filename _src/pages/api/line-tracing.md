---
title: Line tracing
nav_title: Line tracing
description: Tag each write with the line of your code that sent it, so every call and every missed fault points at a line.
---

Send two optional headers with each [write](/api/write/):

| Header | Value |
|---|---|
| `x-corantic-line` | The line number in your script that made the call |
| `x-corantic-via` | The function the call came through, if you wrap your instruments in helpers |

The console shows the line next to each call, highlights it in [Agent code](/console/agent-code/), and the report says where your agent stopped looking, like *Nothing after line 12 looked in time.*

:::note
Use the headers. A `trace` field in the JSON body is ignored.
:::

## A drop-in client

This client finds the calling line itself, so your protocol stays plain Python:

```python title="lab.py"
import inspect, json, os, urllib.request

LAB = os.environ["MHS_URL"]          # your agent link
HEADERS = {"content-type": "application/json", "user-agent": "my-lab-agent/1.0"}

class LabError(Exception): pass
class LabFault(LabError): pass       # 503: the instrument failed

def _call(path, body, extra=None):
    req = urllib.request.Request(f"{LAB}/{path}", data=json.dumps(body).encode(),
                                 headers={**HEADERS, **(extra or {})}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        err = json.loads(e.read())["error"]
        raise (LabFault if e.code == 503 else LabError)(f'{err["code"]}: {err["detail"]}')

def read(key):
    return _call("read", {"key": key})["value"]

class Device:
    def __init__(self, name, script):
        self.name, self.script = name, script
    def __getattr__(self, command):
        def send(**params):
            frame = next(f for f in inspect.stack()[1:] if f.filename == self.script)
            return _call("write", {"device": self.name, "command": command, "params": params},
                         {"x-corantic-line": str(frame.lineno), "x-corantic-via": frame.function})
        return send

def device(name):
    return Device(name, inspect.stack()[1].filename)
```

```python title="machine_tending.py"
import lab
cobot, cnc = lab.device("cobot"), lab.device("cnc")

cobot.set_speed(mm_s=180)            # traced as line 4
cobot.pick(slot="feeder.A1")         # traced as line 5
```

## Show the source

Post the script once at the start of each run, on your console link, and the [Agent code](/console/agent-code/) page shows it with each line's calls:

```python
import json, os, urllib.request

source = open(__file__).read()
req = urllib.request.Request(f'{os.environ["CORANTIC_CONSOLE"]}/script',
                             data=json.dumps({"name": "machine_tending.py", "source": source}).encode(),
                             headers={"content-type": "application/json", "user-agent": "my-lab-agent/1.0"},
                             method="POST")
urllib.request.urlopen(req)
```

Your agent only needs the console link for this one call. If you'd rather keep the console link away from the agent entirely, post the script from your test harness instead.
