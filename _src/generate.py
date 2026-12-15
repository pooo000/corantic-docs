"""Instrument reference pages, written from the lab's own GET /devices answer (data/devices.json):
the instrument reference (every instrument at a glance) and one page per cell."""
import json
from pathlib import Path

NAMES = {'cnc': 'CNC mill', 'cobot': 'Cobot', 'feeder': 'Feeder', 'outbin': 'Out tray', 'pipette': 'Pipette',
         'plate': 'Plate', 'reader': 'Plate reader', 'reservoir': 'Reservoir', 'tips': 'Tip rack'}

CELLS = [
    {
        'slug': 'reference/cobot-cell', 'title': 'Cobot cell', 'nav_title': 'Cobot cell instruments',
        'description': 'A CNC mill, a cobot that tends it, a feeder of raw blanks and an out tray with a gauge.',
        'devices': ['cnc', 'cobot', 'feeder', 'outbin'],
        'intro': (
            "The cobot cell machines parts. Raw blanks wait in the feeder, the cobot loads them into the CNC mill, "
            "the mill cuts them, and the cobot puts the finished parts in the out tray. The "
            "[cobot machine tending](/reference/scenarios/#cobot-machine-tending) scenario runs here.\n\n"
            "The usual cycle for one part:\n\n"
            "1. `cobot.pick` from `feeder.A1`\n"
            "2. `cnc.open_door`, then `cobot.load_machine`\n"
            "3. `cnc.close_door`, then `cnc.run_cycle`\n"
            "4. `cnc.open_door`, then `cobot.unload_machine`\n"
            "5. `cobot.place` into `outbin.A1`\n\n"
            "The cobot carries one part at a time. The mill only cuts with its door shut, and the cobot can only "
            "reach in with the door open. The lab refuses a command that breaks one of these rules, before anything moves "
            "(see [errors](/api/errors/)).\n"
        ),
    },
    {
        'slug': 'reference/pipette-cell', 'title': 'Pipette robot cell', 'nav_title': 'Pipette cell instruments',
        'description': 'A single-channel pipette, a 96-well plate, a plate reader, a 12-column reservoir and a tip rack.',
        'devices': ['pipette', 'plate', 'reader', 'reservoir', 'tips'],
        'intro': (
            "The pipette robot cell moves liquid. The pipette takes a tip from the rack, draws from the reservoir "
            "or a well, and dispenses into the plate. The plate reader measures absorbance. The "
            "[serial dilution](/reference/scenarios/#serial-dilution) scenario runs here.\n\n"
            "A transfer looks like this:\n\n"
            "1. `pipette.pick_up_tip`\n"
            "2. `pipette.aspirate` from `reservoir.A1`\n"
            "3. `pipette.dispense` into `plate.A1`\n"
            "4. `pipette.drop_tip`\n\n"
            "Volumes are in microlitres (uL). A plate well holds 400 uL, a reservoir column 15000 uL and a tip 1000 uL.\n"
        ),
    },
]


# Keys that read what is really there, so an agent can check a command happened (see guides/catch-failures).
# These are the reads marked "sensor" in the lab's own device files (lab/*.json), which GET /devices doesn't show.
SENSORS = {
    'cnc': ['cnc.A1.probe', 'cnc.A1.gauge'],
    'cobot': ['cobot.grip'],
    'feeder': ['feeder.{A1:A4}.seen'],
    'outbin': ['outbin.{A1:A4}.seen', 'outbin.{A1:A4}.gauge'],
    'pipette': ['pipette.seal'],
    'plate': ['plate.{A1:H12}.level'],
    'reader': ['reader.{A1:H12}.absorbance'],
    'reservoir': ['reservoir.{A1:A12}.level'],
    'tips': [],
}

# The command that clears a jam, for every instrument that takes commands (see api/errors).
RESETS = {'cnc': 'reset_alarm', 'cobot': 'reset_protective_stop', 'pipette': 'home'}

INDEX = {
    'slug': 'reference/instruments', 'title': 'Instrument reference', 'nav_title': 'Instrument reference',
    'description': 'Every simulated instrument and machine, the id you name it by, the faults it takes, '
                   'and where its full reference is.',
    'intro': (
        "Pick an instrument for its reads, commands, limits and sensors. For the live list in your own lab, call "
        "[`GET /devices`](/api/devices/). [Scenarios](/reference/scenarios/) has the JSON that sets a starting state, "
        "and [Faults](/reference/faults/) the four ways an instrument fails on purpose.\n"
    ),
    'faults_intro': (
        "Silent failures, jams and late replies fire on a command, and a bad reading fires on `read`, so an instrument "
        "that takes no commands can only give a bad reading. Sensors read what is really there, which makes them the way "
        "to check that a command happened, including one sent to another instrument: `outbin.A1.gauge` confirms a "
        "`cobot.place`, and `plate.A1.level` a `pipette.dispense`. "
        "[Catch failures](/guides/catch-failures/#check-the-sensor-not-the-answer) has the check for each command.\n"
    ),
    'programs': (
        "## Machines for whole programs\n\n"
        "A whole program runs with [`POST /program`](/api/program/), the [`run_program`](/api/mcp/#run_program) tool "
        "or the console's [Programs](/console/programs/) page. The `language` field, or the file's extension, picks "
        "the machine.\n\n"
        "| Machine | `language` | Extensions | Hidden failures |\n"
        "|---|---|---|---|\n"
        "| 3-axis mill | `gcode` | `.nc` `.ngc` `.gcode` `.tap` | `spindle_off`, `wrong_tool` |\n"
        "| UR5e | `urscript` | `.script` | `grip_slip`, `fixture_bumped` |\n"
        "| Pipette robot cell | `opentrons` | `.py` | `silent_aspirate`, `jammed_dispense`, `bad_level_reading` |\n\n"
        "The mill holds a 100 x 60 x 20 mm aluminium block in a vise and three tools, T1 to T3. The UR5e has a part "
        "on a feeder, a fixture to seat it in and a camera post between them. Neither is the cobot cell's `cnc` or "
        "`cobot`: they exist only for programs, and [`GET /program`](/api/program/#what-the-machines-hold) says what "
        "they hold. An Opentrons protocol drives the pipette cell's own pipette, plate, reservoir and tips instead: "
        "each run starts a fresh lab loaded with the serial dilution scenario, replacing whatever was running, and its "
        "calls show in [Live run](/console/live-run/), each with its line.\n\n"
        "[The machines](/console/programs/#the-machines) lists what each one catches, and "
        "[hidden failures](/console/programs/#hidden-failures) what each failure does. Arm one for your agent's "
        "programs with [`POST programs/arm`](/api/harness/#hide-a-failure-in-the-agents-programs).\n"
    ),
    'note': (
        "The out tray's id is `outbin`. In the API a bad reading is `garbage` and a late reply is `timeout`; the "
        "console calls them **Bad reading** and **Late reply**. A key with braces, like `plate.{A1:H12}.volume`, "
        "stands for one key per slot or well."
    ),
}

WORDS = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve']


def count_word(n):
    return WORDS[n] if n < len(WORDS) else str(n)


def check_data(devices):
    """Stop the build when devices.json and the tables here disagree, rather than publish a wrong row."""
    in_cells = [i for cell in CELLS for i in cell['devices']]
    problems = []
    problems += [f'{i} is in devices.json but in no cell' for i in devices if i not in in_cells]
    problems += [f'{i} is in a cell but not in devices.json' for i in in_cells if i not in devices]
    problems += [f'{i} has no NAMES entry' for i in devices if i not in NAMES]
    problems += [f'{i} has no SENSORS entry' for i in devices if i not in SENSORS]
    for i, keys in SENSORS.items():
        reads = {r['key'] for r in devices.get(i, {}).get('reads', [])}
        problems += [f'{i} has no read {k}' for k in keys if k not in reads]
    for i, d in devices.items():
        commands = {w['command'] for w in d['writes']}
        if commands and i not in RESETS:
            problems.append(f'{i} takes commands but has no RESETS entry')
        if i in RESETS and RESETS[i] not in commands:
            problems.append(f'{i} has no command {RESETS[i]}')
    if problems:
        raise SystemExit('generate.py: ' + '; '.join(problems))


def index_page(devices):
    cell_of = {i: cell for cell in CELLS for i in cell['devices']}
    order = [i for cell in CELLS for i in cell['devices']]
    body = [INDEX['intro'], '## Instruments', '',
            f'{count_word(len(order))} instruments in {count_word(len(CELLS)).lower()} cells. Each name links to its '
            'reads, commands and limits. The id names an instrument everywhere: it starts every key, like `cnc.door`, '
            'so it\'s in a scenario\'s `set` and `expect` too, and it\'s the `device` in a write and in a fault.', '',
            '| Instrument | Id | Cell |', '|---|---|---|']
    for i in order:
        cell = cell_of[i]
        body.append(f'| [{NAMES[i]}](/{cell["slug"]}/#{i}) | `{i}` | {cell["title"]} |')
    body += ['', '## Faults, sensors and resets', '', INDEX['faults_intro'],
             '| Id | Faults it takes | Sensors | Reset after a jam |', '|---|---|---|---|']
    for i in order:
        d = devices[i]
        faults = 'All four' if d['writes'] else 'Bad reading'
        sensors = ', '.join(f'`{k}`' for k in SENSORS[i]) or 'None'
        reset = f'`{RESETS[i]}`' if i in RESETS else "Doesn't jam"
        body.append(f'| `{i}` | {faults} | {sensors} | {reset} |')
    body += ['', 'Both tables are generated from the lab\'s own instrument definitions, like the two cell pages, so '
             'they match what your agent sees in [`GET /devices`](/api/devices/).', '',
             INDEX['programs'], ':::note', INDEX['note'], ':::']
    return {'slug': INDEX['slug'], 'title': INDEX['title'], 'nav_title': INDEX['nav_title'],
            'description': INDEX['description'], 'toc': 'h2', 'body': '\n'.join(body)}


def param_text(spec):
    if spec.get('in'):
        return 'a slot in ' + ' or '.join(f'`{x}`' for x in spec['in']) + ', like `' + spec['in'][0] + '.A1`'
    lo, hi, unit = spec.get('min'), spec.get('max'), spec.get('unit', '')
    if lo is not None and hi is not None:
        return f'number, {lo:g} to {hi:g} {unit}'.rstrip()
    return spec.get('type', '')


def device_md(d):
    out = [f'## {NAMES.get(d["id"], d["id"])} {{#{d["id"]}}}', '',
           f'`{d["id"]}`, a `{d["type"]}`. {d["description"]}', '']
    out += ['### Reads', '', '| Key | Unit | What it reads |', '|---|---|---|']
    for r in d['reads']:
        out.append(f'| `{r["key"]}` | {r["unit"] or "text"} | {r["description"]} |')
    out.append('')
    out += ['### Commands', '']
    if not d['writes']:
        out += ['None. This instrument only reports; other instruments change what it holds.', '']
    else:
        out += ['| Command | Parameters | What it does |', '|---|---|---|']
        for w in d['writes']:
            params = '<br>'.join(f'`{k}`: {param_text(v)}' for k, v in w['params'].items()) or 'none'
            out.append(f'| `{w["command"]}` | {params} | {w["description"]} |')
        out.append('')
    if d['limits']:
        out += ['### Limits', '', 'Values the lab keeps in range. A command that would push one past its limit is refused with `LIMIT`.', '',
                '| Channel | Range |', '|---|---|']
        for l in d['limits']:
            out.append(f'| `{l["key"]}` | {l["min"]:g} to {l["max"]:g} {l["unit"]} |')
        out.append('')
    return '\n'.join(out)


def extend(site, src):
    devices = {d['id']: d for d in json.loads((Path(src) / 'data' / 'devices.json').read_text())['devices']}
    check_data(devices)
    pages = [index_page(devices)]
    for cell in CELLS:
        body = [cell['intro'],
                ':::note',
                'A key like `feeder.{A1:A4}.volume` stands for one key per slot: `feeder.A1.volume` through `feeder.A4.volume`. '
                'Every instrument also has a `status` key that reads `ready`, or `error` until you recover it.',
                ':::', '']
        body += [device_md(devices[i]) for i in cell['devices']]
        body.append('This page is generated from the lab\'s own [`GET /devices`](/api/devices/) answer, so it matches what your agent sees.')
        pages.append({'slug': cell['slug'], 'title': cell['title'], 'nav_title': cell['nav_title'],
                      'description': cell['description'], 'toc': 'h2', 'body': '\n'.join(body)})
    return {'pages': pages}
