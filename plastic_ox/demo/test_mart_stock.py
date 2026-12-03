#!/usr/bin/env python3
"""Link Cord, trade-evolution items and specialty balls on the mart shelves.

Static part: the Link Cord is named "Link Cord"; every city mart lists the
items this change put there; the Goldenrod Evolution Corner has all six
stones; the 4F shopper explains badge-locked evolutions and the Pokedex.

Emulator part (mGBA, needs pokeemerald.gba):
  marts  talk to each clerk in the real ROM and compare the open mart's item
         list with the stock table in the script source.
  npc    talk to the Goldenrod 4F shopper and read the printed advice.
  cord   use the Link Cord from the party menu: Haunter evolves with eight
         badges and stays put with none (tier lock); Onix holding a Metal Coat
         and Clamperl holding a Deep Sea Scale evolve; a bare Onix does not.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_mart_stock.py [static|marts|npc|cord]

Setup writes emulator RAM only (party, badge flags); never ROM or saves.
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[2]

REGIONAL = 'data/scripts/plastic_ox_regional_mart.inc'
# map dir -> (clerk script, stock source file, stock label, items that must be on the shelf)
MARTS = {
    'Mart_Johto_hns': ('Mart_Johto_hns_EventScript_Clerk', None, 'Mart_Johto_hns_Pokemart', ['ITEM_FRIEND_BALL']),
    'RustboroCity_Mart': ('RustboroCity_Mart_EventScript_Clerk', None, 'RustboroCity_Mart_Pokemart_Basic',
                          ['ITEM_NEST_BALL']),
    'EcruteakCity_Mart_hns': ('PoxRegionalMart', REGIONAL, 'PoxRegionalMart_Stock',
                              ['ITEM_TIMER_BALL', 'ITEM_FAST_BALL', 'ITEM_LEVEL_BALL']),
    'FortreeCity_Mart': ('FortreeCity_Mart_EventScript_Clerk', None, 'FortreeCity_Mart_Pokemart',
                         ['ITEM_NET_BALL', 'ITEM_LURE_BALL', 'ITEM_KINGS_ROCK']),
    'LavenderTown_Mart_Frlg': ('LavenderTown_Mart_EventScript_Clerk', None, 'LavenderTown_Mart_Items',
                               ['ITEM_REPEAT_BALL']),
    'CinnabarIsland_Mart_Frlg': ('CinnabarIsland_Mart_EventScript_Clerk', None, 'CinnabarIsland_Mart_Items',
                                 ['ITEM_LINKING_CORD', 'ITEM_DIVE_BALL', 'ITEM_DEEP_SEA_TOOTH',
                                  'ITEM_DEEP_SEA_SCALE']),
    'MossdeepCity_Mart': ('MossdeepCity_Mart_EventScript_Clerk', None, 'MossdeepCity_Mart_Pokemart',
                          ['ITEM_NET_BALL', 'ITEM_DIVE_BALL', 'ITEM_LURE_BALL', 'ITEM_METAL_COAT',
                           'ITEM_DRAGON_SCALE']),
    'Mart_Kanto_hns': ('PoxSaffronMart', REGIONAL, 'PoxSaffronMart_Stock',
                       ['ITEM_LUXURY_BALL', 'ITEM_TIMER_BALL', 'ITEM_UPGRADE']),
    'BlackthornCity_Mart_hns': ('BlackthornCity_Mart_EventScript_Clerk', None, 'BlackthornCity_Mart_Pokemart',
                                ['ITEM_TIMER_BALL', 'ITEM_REPEAT_BALL', 'ITEM_HEAVY_BALL', 'ITEM_LEVEL_BALL']),
}
JOHTO_BALLS = ['ITEM_%s_BALL' % b for b in ('FAST', 'LEVEL', 'LURE', 'HEAVY', 'LOVE', 'FRIEND', 'MOON')]
STONES = ['ITEM_FIRE_STONE', 'ITEM_WATER_STONE', 'ITEM_THUNDER_STONE', 'ITEM_LEAF_STONE',
          'ITEM_MOON_STONE', 'ITEM_SUN_STONE']
DEPT_4F = 'GoldenrodCity_DepartmentStore_4F_hns'
ADVICE = 'PoxGoldenrod_GoldenrodCity_DepartmentStore_4F_hns_2'


def stock(mapname):
    _clerk, src, label, _need = MARTS[mapname]
    text = (ROOT / (src or f'data/maps/{mapname}/scripts.inc')).read_text()
    body = re.search(re.escape(label) + r':+\n((?:\t\.2byte \w+\n)+)', text)[1]
    return [n for n in re.findall(r'\.2byte (\w+)', body) if n != 'ITEM_NONE']


def events(mapname):
    return json.loads((ROOT / f'data/maps/{mapname}/map.json').read_text())


def static_checks():
    items_h = (ROOT / 'src/data/items.h').read_text()
    entry = items_h.split('[ITEM_LINKING_CORD] =')[1].split('},')[0]
    assert 'ITEM_NAME("Link Cord")' in entry, entry[:200]
    print('ok  ITEM_LINKING_CORD is named "Link Cord"')
    for mapname, (clerk, _src, _label, need) in MARTS.items():
        have = stock(mapname)
        assert not set(need) - set(have), (mapname, set(need) - set(have))
        assert len(have) == len(set(have)), (mapname, 'duplicate stock', have)
        assert any(o['script'] == clerk for o in events(mapname)['object_events']), (mapname, clerk)
    print('ok  %d city marts list their specialty balls and trade-evolution items' % len(MARTS))
    inc = (ROOT / 'data/scripts/plastic_ox_goldenrod.inc').read_text()
    shelf = re.search(r'PoxGoldenrod_Shop4F_Items:\n((?:\t\.2byte \w+\n)+)', inc)[1]
    assert not set(STONES) - set(re.findall(r'\.2byte (\w+)', shelf)), shelf
    shelf2 = re.search(r'PoxGoldenrod_Shop2F_Items:\n((?:\t\.2byte \w+\n)+)', inc)[1]
    for ball in ('ITEM_LUXURY_BALL', 'ITEM_LOVE_BALL', 'ITEM_MOON_BALL'):
        assert ball in shelf2, ball
    print('ok  Goldenrod 4F sells all six stones; 2F sells the Luxury, Love and Moon Balls')
    sold = set(re.findall(r'\.2byte (\w+)', shelf2)).union(*(stock(m) for m in MARTS))
    for ball in JOHTO_BALLS:
        price = re.search(r'\.price = ([^,]+),', items_h.split('[%s] =' % ball)[1])[1]
        assert price == '600', (ball, price)       # 0 would be a giveaway; stays under the Ultra Ball's 800
        assert ball in sold, ball
    print('ok  all seven Johto balls cost 600 and are on a shelf somewhere')
    text = (ROOT / f'data/maps/{DEPT_4F}/scripts.inc').read_text().split(ADVICE + '_Text:')[1].split('$')[0]
    assert 'BADGES' in text and 'POKéDEX' in text and 'LOCKED' in text, text
    print('ok  Goldenrod 4F shopper mentions badges, LOCKED and the Pokedex')


def sides(g, mapname, pos):
    """Free tiles a customer can talk from: across a counter first, then adjacent."""
    door = events(mapname)['warp_events'][0]
    g.warp(mapname, door['x'], door['y'] - 1)
    for dist in (2, 1):
        for facing, (dx, dy) in (('LEFT', (1, 0)), ('RIGHT', (-1, 0)), ('UP', (0, 1)), ('DOWN', (0, -1))):
            if g.collision_at(pos[0] + dx * dist, pos[1] + dy * dist)[0] == 0:
                yield facing, dist


def marts():
    from test_story import StoryGame
    from test_goldenrod_deptstore import open_mart, close, item_id
    g = StoryGame()
    for mapname, (clerk, _src, _label, need) in MARTS.items():
        pos = next((o['x'], o['y']) for o in events(mapname)['object_events'] if o['script'] == clerk)
        want = [item_id(n) for n in stock(mapname)]
        for facing, dist in list(sides(g, mapname, pos)):
            try:
                got = open_mart(g, mapname, pos, facing, dist)
                break
            except AssertionError:
                close(g)
        else:
            raise AssertionError(('no side of the clerk opens the mart', mapname, pos))
        assert got == want, (mapname, got, want)
        for n in need:
            assert item_id(n) in got, (mapname, n)
        close(g)
        print('ok  %s clerk sells %s' % (mapname, ', '.join(n.removeprefix('ITEM_') for n in need)), flush=True)


def npc():
    from test_sudowoodo_v1 import SudoGame, talk
    from walklib import K
    g = SudoGame()
    kid = next(o for o in events(DEPT_4F)['object_events'] if o['script'] == ADVICE)
    g.warp(DEPT_4F, 9, 5)
    for key, (dx, dy) in ((K.KEY_UP, (0, 1)), (K.KEY_LEFT, (1, 0)), (K.KEY_RIGHT, (-1, 0)), (K.KEY_DOWN, (0, -1))):
        if g.collision_at(kid['x'] + dx, kid['y'] + dy)[0] == 0:
            g.warp(DEPT_4F, kid['x'] + dx, kid['y'] + dy)
            g.frame(60)
            said = ' '.join(' '.join(talk(g, key)['text']).replace('\\n', ' ').split())
            if said:
                break
    else:
        raise AssertionError('could not talk to the 4F shopper')
    for frag in ('LOCKED', 'BADGES', 'DEX'):
        assert frag in said, (frag, said)
    print('ok  4F shopper says:', said, flush=True)


def cord():
    from test_sudowoodo_v1 import SudoGame, const, give_item, run_code
    from test_qol import opcode
    from walklib import K
    cord_id = const('ITEM_LINKING_CORD', 'items.h')

    def attempt(species, badges, held=None):
        """Fresh game, one party mon, Link Cord used on it from the party menu."""
        g = SudoGame()
        assert g.count() == 0, g.count()
        flags = (1 << 0) if held else 0
        code = (opcode(g, 'callnative') + struct.pack('<I', g.syms['ScrCmd_createmon'] | 1)
                + bytes([0, 6]) + struct.pack('<HHI', const(species, 'species.h'), 40, flags)
                + (struct.pack('<H', const(held, 'items.h')) if held else b''))
        assert run_code(g, code), 'createmon did not finish'
        assert g.party_species(0) == const(species, 'species.h'), g.party_species(0)
        for i in range(8):
            g.flag('FLAG_BADGE%02d_GET' % (i + 1), i < badges)
        give_item(g, cord_id)
        main = g.syms['gMain']
        g.write(g.syms['gSpecialVar_ItemId'], cord_id, 2)
        # The bag normally sets this before opening the party menu.
        g.write(g.syms['gItemUseCB'], g.syms['ItemUseCB_EvolutionStone'] | 1, 4)
        g.write(main + 8, g.syms['CB2_ReturnToField'] | 1, 4)
        g.write(main + 0x438, 0)
        g.write(main + 4, g.syms['CB2_ShowPartyMenuForItemUse'] | 1, 4)
        g.frame(150)
        def lead():                          # None while the evolution scene is rewriting the mon
            try:
                return g.party_species(0)
            except AssertionError:
                return None
        before = lead()
        for _ in range(150):                 # use it on the lead, then ride out the evolution scene
            g.tap(K.KEY_A, hold=2, wait=30)
            if lead() not in (before, None):
                break
        g.frame(120)
        return g.party_species(0)

    assert attempt('SPECIES_HAUNTER', 8) == const('SPECIES_GENGAR', 'species.h')
    print('ok  8 badges: Link Cord evolves Haunter into Gengar', flush=True)
    assert attempt('SPECIES_HAUNTER', 0) == const('SPECIES_HAUNTER', 'species.h')
    print('ok  0 badges: Gengar is tier-locked, the Link Cord does nothing', flush=True)
    assert attempt('SPECIES_ONIX', 8, 'ITEM_METAL_COAT') == const('SPECIES_STEELIX', 'species.h')
    print('ok  Link Cord evolves Onix holding a Metal Coat into Steelix', flush=True)
    assert attempt('SPECIES_ONIX', 8) == const('SPECIES_ONIX', 'species.h')
    print('ok  Onix without the Metal Coat does not evolve', flush=True)
    assert attempt('SPECIES_CLAMPERL', 8, 'ITEM_DEEP_SEA_SCALE') == const('SPECIES_GOREBYSS', 'species.h')
    print('ok  Link Cord evolves Clamperl holding a Deep Sea Scale into Gorebyss', flush=True)


if __name__ == '__main__':
    for name, check in [('static', static_checks), ('marts', marts), ('npc', npc), ('cord', cord)]:
        if len(sys.argv) == 1 or name in sys.argv:
            check()
    print('test_mart_stock: all passed')
