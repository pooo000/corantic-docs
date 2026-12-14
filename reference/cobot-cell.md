# Cobot cell

> A CNC mill, a cobot that tends it, a feeder of raw blanks and an out tray with a gauge.

The cobot cell machines parts. Raw blanks wait in the feeder, the cobot loads them into the CNC mill, the mill cuts them, and the cobot puts the finished parts in the out tray. The [cobot machine tending](/reference/scenarios/#cobot-machine-tending) scenario runs here.

The usual cycle for one part:

1. `cobot.pick` from `feeder.A1`
2. `cnc.open_door`, then `cobot.load_machine`
3. `cnc.close_door`, then `cnc.run_cycle`
4. `cnc.open_door`, then `cobot.unload_machine`
5. `cobot.place` into `outbin.A1`

The cobot carries one part at a time. The mill only cuts with its door shut, and the cobot can only reach in with the door open. The lab refuses a command that breaks one of these rules, before anything moves (see [errors](/api/errors/)).

A key like `feeder.{A1:A4}.volume` stands for one key per slot: `feeder.A1.volume` through `feeder.A4.volume`. Every instrument also has a `status` key that reads `ready`, or `error` until you recover it.
## CNC mill {#cnc}

`cnc`, a `cnc_mill`. Three-axis CNC mill with an automatic door and a single-part fixture (A1). The spindle only runs with the door shut.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `cnc.door` | state | 1 when the door is open, 0 when shut. |
| `cnc.A1.volume` | parts | Parts in the fixture. |
| `cnc.A1.probe` | parts | Touch probe on the fixture: 1 when a part is clamped. |
| `cnc.A1.gauge` | fraction | In-process gauge: 1 when the part in the fixture is machined to print, 0 when raw. |
| `cnc.status` | text | ready, or error until recovered. |

### Commands

| Command | Parameters | What it does |
|---|---|---|
| `reset_alarm` | none | Clear a machine alarm. |
| `open_door` | none | Open the door. |
| `close_door` | none | Close the door. |
| `run_cycle` | none | Run the machining program on the part in the fixture. Door must be shut. |

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `cnc.door` | 0 to 1 state |
| `cnc.A1.volume` | 0 to 1 parts |

## Cobot {#cobot}

`cobot`, a `collaborative_robot`. Six-axis collaborative arm with a vacuum gripper, tending the CNC. Carries one part at a time. Speed is capped at 250 mm/s for working next to people.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `cobot.volume` | parts | Parts held by the gripper. |
| `cobot.speed` | mm/s | Current tool speed setting. |
| `cobot.grip` | parts | Vacuum sensor on the gripper: 1 when a part is sealed on the cup, 0 when not. |
| `cobot.status` | text | ready, or error until recovered. |

### Commands

| Command | Parameters | What it does |
|---|---|---|
| `reset_protective_stop` | none | Clear a protective stop and return the arm to its safe home pose. |
| `set_speed` | `mm_s`: number, 1 to 250 mm/s | Set the tool speed. |
| `pick` | `slot`: a slot in `feeder` or `outbin`, like `feeder.A1` | Pick one part from a feeder or output slot. |
| `place` | `slot`: a slot in `feeder` or `outbin`, like `feeder.A1` | Place the held part into a feeder or output slot. |
| `load_machine` | none | Reach into the CNC and set the held part in the fixture. The CNC door must be open. |
| `unload_machine` | none | Reach into the CNC and take the part out of the fixture. The CNC door must be open. |

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `cobot.volume` | 0 to 1 parts |
| `cobot.speed` | 0 to 250 mm/s |

## Feeder {#feeder}

`feeder`, a `part_feeder`. Infeed tray of raw blanks, slots A1 to A4, one part per slot.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `feeder.{A1:A4}.volume` | parts | Parts in the slot. |
| `feeder.{A1:A4}.seen` | parts | Overhead camera: 1 when it sees a part in the slot. |
| `feeder.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `feeder.{A1:A4}.volume` | 0 to 1 parts |

## Out tray {#outbin}

`outbin`, a `outfeed_tray`. Outfeed tray for finished parts, slots A1 to A4, with an inspection gauge over each slot.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `outbin.{A1:A4}.volume` | parts | Parts in the slot. |
| `outbin.{A1:A4}.seen` | parts | Overhead camera: 1 when it sees a part in the slot. |
| `outbin.{A1:A4}.gauge` | fraction | Inspection gauge: 1 when the part in the slot is machined to print. |
| `outbin.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `outbin.{A1:A4}.volume` | 0 to 1 parts |

This page is generated from the lab's own [`GET /devices`](/api/devices/) answer, so it matches what your agent sees.
