#!/usr/bin/env python3
"""Layout edits behind the Mossdeep -> Meteor Falls road. Idempotent.

  Mossdeep north    <-> Route 19 south        open-sea seam (south_isles SEAMS)
  Route 19 north     -> Saffron south gate    gatehouse door (region_v7 GATE_ROOMS)
  Saffron north gate -> Route 34 south gate   gatehouse door (region_v7 GATE_ROOMS)
  Route 34 north    <-> Route 115 south       tall-grass seam (region_v7 SEAM_TRAILS)

Route 19 (HNS) loses the old Fuchsia approach at its top: a copy of the
gatehouse HNS Saffron draws below its south gate (Kanto General primary
metatiles, so it renders under Route 19's Fuchsia secondary unchanged) takes
its place, doors at (11,5)/(12,5). The rocks along Route 19's south edge are cleared so the
channel meets Mossdeep's north water. Route 34's north path and the strip of
Route 115 it opens onto become tall grass (metatile 0x00D in both tilesets).

    python3 plastic_ox/alpha/mossdeep_north_road.py
"""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TALL_GRASS = 0x00D
ROCKS = {0x110, 0x111, 0x118, 0x119, 0x1CB, 0x1CC, 0x1D3, 0x1D4}


def layout(layout_id):
    layouts = json.loads((ROOT / 'data/layouts/layouts.json').read_text())['layouts']
    l = next(l for l in layouts if l.get('id') == layout_id)
    path = ROOT / l['blockdata_filepath']
    w = l['width']
    return path, w, list(struct.unpack(f'<{w * l["height"]}H', path.read_bytes()))


def grass(value):
    # Keep the cell's elevation; walkable tall grass.
    return (value & 0xF000) | TALL_GRASS


def route19():
    _, ws, saffron = layout('LAYOUT_SAFFRON_CITY_HNS')
    _, w, b = layout('LAYOUT_ROUTE19_HNS')
    cells = {}
    # Saffron's own south gatehouse and the trees beside it (Saffron x 24..33,
    # rows 47..54) replace the old Fuchsia approach at Route 19 x 7..16, rows
    # 0..7. Its doors land at (11,5)/(12,5).
    for y in range(8):
        for i in range(10):
            cells[7 + i, y] = saffron[(47 + y) * ws + 24 + i]
    water = b[45 * w + 10]
    # Open channel south to Mossdeep: clear the rock line under the islet.
    for y in range(57, 60):
        for x in range(0, 18):
            if (b[y * w + x] & 0x3FF) in ROCKS:
                cells[x, y] = water
    return cells


def route34():
    _, w, b = layout('LAYOUT_ROUTE34_HNS')
    return {(x, y): grass(b[y * w + x]) for y in range(4) for x in range(25, 29)}


def route115():
    _, w, b = layout('LAYOUT_ROUTE115')
    return {(x, y): grass(b[y * w + x]) for y in range(76, 80) for x in range(19, 24)
            if (b[y * w + x] & 0x3FF) == 0x001}


def apply(layout_id, cells):
    path, w, blocks = layout(layout_id)
    changed = 0
    for (x, y), value in cells.items():
        if blocks[y * w + x] != value:
            blocks[y * w + x] = value
            changed += 1
    path.write_bytes(struct.pack(f'<{len(blocks)}H', *blocks))
    print(f'{layout_id}: {changed} block(s) changed')


if __name__ == '__main__':
    apply('LAYOUT_ROUTE19_HNS', route19())
    apply('LAYOUT_ROUTE34_HNS', route34())
    apply('LAYOUT_ROUTE115', route115())
