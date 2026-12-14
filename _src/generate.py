"""Instrument reference pages, written from the lab's own GET /devices answer (data/devices.json)."""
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
    pages = []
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
