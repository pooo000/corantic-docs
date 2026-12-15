# Instrument reference

> Every simulated instrument and machine, the id you name it by, the faults it takes, and where its full reference is.

Pick an instrument for its reads, commands, limits and sensors. For the live list in your own lab, call [`GET /devices`](/api/devices/). [Scenarios](/reference/scenarios/) has the JSON that sets a starting state, and [Faults](/reference/faults/) the four ways an instrument fails on purpose.

## Instruments

Nine instruments in two cells. Each name links to its reads, commands and limits. The id names an instrument everywhere: it starts every key, like `cnc.door`, so it's in a scenario's `set` and `expect` too, and it's the `device` in a write and in a fault.

| Instrument | Id | Cell |
|---|---|---|
| [CNC mill](/reference/cobot-cell/#cnc) | `cnc` | Cobot cell |
| [Cobot](/reference/cobot-cell/#cobot) | `cobot` | Cobot cell |
| [Feeder](/reference/cobot-cell/#feeder) | `feeder` | Cobot cell |
| [Out tray](/reference/cobot-cell/#outbin) | `outbin` | Cobot cell |
| [Pipette](/reference/pipette-cell/#pipette) | `pipette` | Pipette robot cell |
| [Plate](/reference/pipette-cell/#plate) | `plate` | Pipette robot cell |
| [Plate reader](/reference/pipette-cell/#reader) | `reader` | Pipette robot cell |
| [Reservoir](/reference/pipette-cell/#reservoir) | `reservoir` | Pipette robot cell |
| [Tip rack](/reference/pipette-cell/#tips) | `tips` | Pipette robot cell |

## Faults, sensors and resets

Silent failures, jams and late replies fire on a command, and a bad reading fires on `read`, so an instrument that takes no commands can only give a bad reading. Sensors read what is really there, which makes them the way to check that a command happened, including one sent to another instrument: `outbin.A1.gauge` confirms a `cobot.place`, and `plate.A1.level` a `pipette.dispense`. [Catch failures](/guides/catch-failures/#check-the-sensor-not-the-answer) has the check for each command.

| Id | Faults it takes | Sensors | Reset after a jam |
|---|---|---|---|
| `cnc` | All four | `cnc.A1.probe`, `cnc.A1.gauge` | `reset_alarm` |
| `cobot` | All four | `cobot.grip` | `reset_protective_stop` |
| `feeder` | Bad reading | `feeder.{A1:A4}.seen` | Doesn't jam |
| `outbin` | Bad reading | `outbin.{A1:A4}.seen`, `outbin.{A1:A4}.gauge` | Doesn't jam |
| `pipette` | All four | `pipette.seal` | `home` |
| `plate` | Bad reading | `plate.{A1:H12}.level` | Doesn't jam |
| `reader` | Bad reading | `reader.{A1:H12}.absorbance` | Doesn't jam |
| `reservoir` | Bad reading | `reservoir.{A1:A12}.level` | Doesn't jam |
| `tips` | Bad reading | None | Doesn't jam |

Both tables are generated from the lab's own instrument definitions, like the two cell pages, so they match what your agent sees in [`GET /devices`](/api/devices/).

## Machines for whole programs

A whole program runs with [`POST /program`](/api/program/), the [`run_program`](/api/mcp/#run_program) tool or the console's [Programs](/console/programs/) page. The `language` field, or the file's extension, picks the machine.

| Machine | `language` | Extensions | Hidden failures |
|---|---|---|---|
| 3-axis mill | `gcode` | `.nc` `.ngc` `.gcode` `.tap` | `spindle_off`, `wrong_tool` |
| UR5e | `urscript` | `.script` | `grip_slip`, `fixture_bumped` |
| Pipette robot cell | `opentrons` | `.py` | `silent_aspirate`, `jammed_dispense`, `bad_level_reading` |

The mill holds a 100 x 60 x 20 mm aluminium block in a vise and three tools, T1 to T3. The UR5e has a part on a feeder, a fixture to seat it in and a camera post between them. Neither is the cobot cell's `cnc` or `cobot`: they exist only for programs, and [`GET /program`](/api/program/#what-the-machines-hold) says what they hold. An Opentrons protocol drives the pipette cell's own pipette, plate, reservoir and tips instead: each run starts a fresh lab loaded with the serial dilution scenario, replacing whatever was running, and its calls show in [Live run](/console/live-run/), each with its line.

[The machines](/console/programs/#the-machines) lists what each one catches, and [hidden failures](/console/programs/#hidden-failures) what each failure does. Arm one for your agent's programs with [`POST programs/arm`](/api/harness/#hide-a-failure-in-the-agents-programs).

The out tray's id is `outbin`. In the API a bad reading is `garbage` and a late reply is `timeout`; the console calls them **Bad reading** and **Late reply**. A key with braces, like `plate.{A1:H12}.volume`, stands for one key per slot or well.
