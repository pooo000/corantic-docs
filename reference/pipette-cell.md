# Pipette robot cell

> A single-channel pipette, a 96-well plate, a plate reader, a 12-column reservoir and a tip rack.

The pipette robot cell moves liquid. The pipette takes a tip from the rack, draws from the reservoir or a well, and dispenses into the plate. The plate reader measures absorbance. The [serial dilution](/reference/scenarios/#serial-dilution) scenario runs here.

A transfer looks like this:

1. `pipette.pick_up_tip`
2. `pipette.aspirate` from `reservoir.A1`
3. `pipette.dispense` into `plate.A1`
4. `pipette.drop_tip`

Volumes are in microlitres (uL). A plate well holds 400 uL, a reservoir column 15000 uL and a tip 1000 uL.

A key like `feeder.{A1:A4}.volume` stands for one key per slot: `feeder.A1.volume` through `feeder.A4.volume`. Every instrument also has a `status` key that reads `ready`, or `error` until you recover it.
## Pipette {#pipette}

`pipette`, a `liquid_handler`. Single-channel pipetting head on the liquid handler. Moves 1 to 1000 uL per aspirate or dispense, using disposable tips from the tip rack.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `pipette.volume` | uL | Liquid held in the attached tip. |
| `pipette.tip` | count | 1 when a tip is attached, 0 when not. |
| `pipette.seal` | count | Pressure check across the tip: 1 when a tip is sealed on the pipette, 0 when none is. Liquid sensing works through this seal. |
| `pipette.status` | text | ready, or error until recovered. |

### Commands

| Command | Parameters | What it does |
|---|---|---|
| `home` | none | Move the head to its home position and clear any error. |
| `pick_up_tip` | none | Attach the next tip from the tip rack. |
| `aspirate` | `volume_ul`: number, 1 to 1000 uL<br>`well`: a slot in `plate` or `reservoir`, like `plate.A1` | Draw liquid from a well into the tip. |
| `dispense` | `volume_ul`: number, 1 to 1000 uL<br>`well`: a slot in `plate` or `reservoir`, like `plate.A1` | Push liquid from the tip into a well. |
| `drop_tip` | none | Eject the tip into the trash. Any liquid left in it goes with it. |

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `pipette.volume` | 0 to 1000 uL |
| `pipette.tip` | 0 to 1 count |

## Plate {#plate}

`plate`, a `microplate`. 96-well flat-bottom plate on the deck, wells A1 to H12, 400 uL per well.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `plate.{A1:H12}.volume` | uL | Volume in the well. |
| `plate.{A1:H12}.level` | uL | Liquid level sensor reading for the well, converted to volume. |
| `plate.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `plate.{A1:H12}.volume` | 0 to 400 uL |

## Plate reader {#reader}

`reader`, a `plate_reader`. Absorbance plate reader. Measures each well of the plate on the deck.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `reader.{A1:H12}.absorbance` | AU | Absorbance of the well. |
| `reader.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

## Reservoir {#reservoir}

`reservoir`, a `reservoir`. 12-column reservoir on the deck, columns A1 to A12, 15000 uL per column.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `reservoir.{A1:A12}.volume` | uL | Volume in the column. |
| `reservoir.{A1:A12}.level` | uL | Liquid level sensor reading for the column, converted to volume. |
| `reservoir.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `reservoir.{A1:A12}.volume` | 0 to 15000 uL |

## Tip rack {#tips}

`tips`, a `tip_rack`. Rack of 96 disposable 1000 uL tips.

### Reads

| Key | Unit | What it reads |
|---|---|---|
| `tips.remaining` | count | Tips left in the rack. |
| `tips.status` | text | ready, or error until recovered. |

### Commands

None. This instrument only reports; other instruments change what it holds.

### Limits

Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.

| Channel | Range |
|---|---|
| `tips.remaining` | 0 to 96 count |

This page is generated from the lab's own [`GET /devices`](/api/devices/) answer, so it matches what your agent sees.
