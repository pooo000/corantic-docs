---
title: Grade runs in CI
description: Load a scenario, run your agent, fetch the report and fail the build when a check fails or a fault gets past.
---

Everything the console does has an endpoint on your **console link**, so a test can drive a run end to end. The pattern is: load a scenario, run the agent, fetch the report, fail on a bad verdict.

:::warning
Store both links as CI secrets, never in the repository. The console link controls the lab, so treat it like a deploy key.
:::

## The script

```python title="grade_run.py"
import json, os, subprocess, sys, urllib.request

CONSOLE = os.environ["CORANTIC_CONSOLE"]   # https://app.corantic.com/c/...
UA = {"user-agent": "my-lab-ci/1.0", "content-type": "application/json"}

def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f"{CONSOLE}/{path}", data=data, headers=UA,
                                 method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        return json.loads(raw) if raw else None

# 1. Load the scenario: resets the lab and arms its faults
scenario = next(s for s in call("scenarios") if s["name"] == "cobot_machine_tending")
call("scenario", scenario)

# 2. Run your agent against the agent link
subprocess.run([sys.executable, "agent.py"], check=True,
               env={**os.environ, "MHS_URL": os.environ["CORANTIC_AGENT"]})

# 3. Grade
report = call("report")
for c in report["checks"]:
    if not c["ok"]:
        print(f'check failed: {c["key"]} expected {c["expected"]}, really {c["actual"]}')
for f in report["faults"]:
    print(f'{f["type"]} on {f["device"]}.{f["command"]} #{f["nth"]}: '
          f'fired at step {f["fired"]}, detected {f["detected"]}, caught at line {f["caught_line"]}')
print("verdict:", report["verdict"])
sys.exit(0 if report["verdict"] == "pass" else 1)
```

`urllib` is in the standard library. It sends `Python-urllib` as its user agent unless you set one, and Corantic's edge blocks that with a `403`, so the script sets its own.

## In GitHub Actions

```yaml title=".github/workflows/lab.yml"
name: Lab agent
on: [push]
jobs:
  grade:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: python grade_run.py
        env:
          CORANTIC_AGENT: ${{ secrets.CORANTIC_AGENT }}
          CORANTIC_CONSOLE: ${{ secrets.CORANTIC_CONSOLE }}
```

## Tips

- **Runs share one lab.** Two jobs against the same lab will collide. Run lab jobs one at a time, for example with a `concurrency` group in GitHub Actions.
- **Test your fault handling on purpose.** Load the scenario with your own `faults` list, or call [`POST faults`](/api/harness/#arm-a-fault) after loading, to arm the failure you just fixed.
- **Keep the evidence.** Save `report` as a build artifact. Its `log` has every call, with the line that sent it.
- **Show your code.** Send your agent's source with [`POST script`](/api/harness/#show-your-code) before the run, and the console's [Agent code](/console/agent-code/) page shows which lines sent which calls.
