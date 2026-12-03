#!/usr/bin/env python3
"""Party-menu hint for a badge-locked evolution item.

Evolution tier gating blocks Staryu -> Starmie (OU) until six badges. While it
is blocked, the "use item on which Pokemon?" screen must say LOCKED on
Staryu's box, not "No use." (which is for a stone that will never work on that
species). With six badges the box shows neither, as for any usable stone.

The real party menu is opened in item-use mode for a Water Stone and a Fire
Stone at 0 badges, then for the Water Stone at 6 badges. The harness asserts
that Staryu's description strip differs between each pair of states, and
saves the three screens to plastic_ox/demo/shots/evo_stone_*.png so the words
can be read.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_evo_stone_locked.py

Setup writes emulator RAM only (party, badge flags); never ROM or saves.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_sudowoodo_v1 import SudoGame, const
from test_daycare import give_mon

SPECIES_STARYU = const('SPECIES_STARYU', 'species.h')
ITEM_WATER_STONE = const('ITEM_WATER_STONE', 'items.h')
ITEM_FIRE_STONE = const('ITEM_FIRE_STONE', 'items.h')
# The test save starts with an empty party, so Staryu is the lead: the big
# left box, whose description line sits under the level.
STARYU_DESC = (8, 44, 96, 68)


def set_badges(g, n):
    for i in range(8):
        g.flag('FLAG_BADGE%02d_GET' % (i + 1), i < n)


def item_use_screen(g, item, name):
    """Open the party menu as the bag does for a field-use item; return Staryu's hint strip."""
    main = g.syms['gMain']
    g.write(g.syms['gSpecialVar_ItemId'], item, 2)
    g.write(main + 8, g.syms['CB2_ReturnToField'] | 1, 4)
    g.write(main + 0x438, 0)
    g.write(main + 4, g.syms['CB2_ShowPartyMenuForItemUse'] | 1, 4)
    g.frame(150)
    g.shot(name)
    strip = g.fb.to_pil().convert('RGB').crop(STARYU_DESC).tobytes()
    for _ in range(4):                       # back out to the field
        g.tap(g_key_b, hold=2, wait=30)
    g.frame(120)
    return strip


if __name__ == '__main__':
    from walklib import K
    g_key_b = K.KEY_B
    g = SudoGame()
    assert g.count() == 0, g.count()
    give_mon(g, SPECIES_STARYU, 20)
    assert g.party_species(0) == SPECIES_STARYU, g.party_species(0)

    set_badges(g, 0)
    locked = item_use_screen(g, ITEM_WATER_STONE, 'evo_stone_locked')
    no_use = item_use_screen(g, ITEM_FIRE_STONE, 'evo_stone_no_use')
    set_badges(g, 6)
    usable = item_use_screen(g, ITEM_WATER_STONE, 'evo_stone_usable')

    assert locked != no_use, 'badge-locked Water Stone still reads like a useless stone'
    print('ok  0 badges: Water Stone on Staryu is not shown as "No use."')
    assert usable != locked and usable != no_use, 'six badges should clear the hint'
    print('ok  6 badges: the hint is gone and the stone is usable')
