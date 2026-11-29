#!/usr/bin/env python3
"""Move Compendium: tabbed relearner with Gen 3 event-only moves.

The Move Compendium opens straight into the relearner after you pick a party
Pokemon. L/R cycle the tabs that have something to teach (level up, egg,
tutor, event), and the list stays open after a move is taught.

A level 5 Pikachu is given. Its event tab lists Fly (Pikachu event) and
Teeter Dance (inherited from Pichu). Fly is taught from the event tab, the
list refreshes in place, and B backs out to the field.

Screenshots go to plastic_ox/demo/shots/compendium_*.png.
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_story import StoryGame, ROOT
from test_qol import opcode, begin_code
from test_pokedex import give_mon
from walklib import K

STATES = dict(LEVEL_UP=0, EGG=1, TM=2, TUTOR=3, EVENT=4)
MOVES_OFFSET = 16          # sMoveRelearnerStruct->movesToLearn
NUM_CHOICES_OFFSET = 16 + 2 * 60 + 8 * 61 + 1


def move_id(name):
    m = re.search(r'^\s*' + name + r'\s*=\s*(\d+)', (ROOT / 'include/constants/moves.h').read_text(), re.M)
    return int(m[1])


def item_id(name):
    m = re.search(r'^\s*' + name + r'\s*=\s*(\d+)', (ROOT / 'include/constants/items.h').read_text(), re.M)
    return int(m[1])


def callback2(g):
    return g.u32(g.syms['gMain'] + 4) & ~1


def in_relearner(g):
    return callback2(g) == g.syms['CB2_MoveRelearnerMain'] & ~1


def relearner_moves(g):
    base = g.u32(g.syms['sMoveRelearnerStruct'])
    n = g.u8(base + NUM_CHOICES_OFFSET) - 1      # minus CANCEL
    return {g.u16(base + MOVES_OFFSET + 2 * i) for i in range(n)}


def event_moves(species):
    """Expected event tab: the generated table's moves for the species and its pre-evolutions."""
    sys.path.insert(0, str(ROOT / 'plastic_ox/tools'))
    from inherit_prevo_moves import parse_species, ancestors
    _sym, prevos = parse_species()
    rows = re.findall(r'\{ (SPECIES_\w+), (MOVE_\w+) \}', (ROOT / 'src/data/pokemon/plastic_ox_event_moves.h').read_text())
    line = {species} | ancestors(species, prevos)
    return {move_id(mv) for sp, mv in rows if sp in line}


def open_compendium(g, slot):
    g.begin('EventScript_MoveCompendium')
    for _ in range(400):
        if in_relearner(g):
            break
        if callback2(g) == g.syms['CB2_UpdatePartyMenu'] & ~1:
            # The cursor keeps its last position; walk it to the slot.
            for _ in range(8):
                if g.u8(g.syms['gPartyMenu'] + 9) == slot:
                    break
                g.tap(K.KEY_DOWN, hold=2, wait=8)
        g.tap(K.KEY_A, hold=2, wait=12)
    else:
        raise AssertionError(g.shot('compendium_stuck_open'))
    g.frame(60)


def close_compendium(g):
    for _ in range(len(relearner_moves(g)) + 1):
        g.tap(K.KEY_DOWN)
    g.tap(K.KEY_A, hold=2, wait=60)            # CANCEL -> give up?
    g.tap(K.KEY_A, hold=2, wait=90)            # YES
    for _ in range(300):
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            return
        g.tap(K.KEY_B, hold=2, wait=12)
    raise AssertionError(g.shot('compendium_stuck_close'))


def tab_moves(g, want_state):
    for _ in range(5):
        if state(g) == want_state:
            return relearner_moves(g)
        g.tap(K.KEY_R, hold=2, wait=30)
    raise AssertionError(('tab not offered', want_state, state(g)))


def state(g):
    return g.u8(g.syms['gMoveRelearnerState'])


def main():
    g = StoryGame()
    begin_code(g, opcode(g, 'additem') + struct.pack('<HH', item_id('ITEM_MOVE_COMPENDIUM'), 1) + opcode(g, 'end'))
    g.frame(30)
    slot = give_mon(g, 'SPECIES_PIKACHU', 5)

    g.begin('EventScript_MoveCompendium')
    for _ in range(400):
        if in_relearner(g):
            break
        if callback2(g) == g.syms['CB2_UpdatePartyMenu'] & ~1:
            for _ in range(slot):
                g.tap(K.KEY_DOWN)
        g.tap(K.KEY_A, hold=2, wait=12)
    else:
        raise AssertionError(g.shot('compendium_stuck_open'))
    g.frame(60)
    assert state(g) == STATES['LEVEL_UP'], state(g)
    g.shot('compendium_level_up')
    print('ok  Compendium opens straight into the level-up tab')

    seen = [state(g)]
    for _ in range(4):
        g.tap(K.KEY_R, hold=2, wait=30)
        seen.append(state(g))
    assert seen[-1] == seen[0], ('R wraps back', seen)
    assert STATES['TM'] not in seen, seen
    assert {STATES['EGG'], STATES['TUTOR'], STATES['EVENT']} <= set(seen), seen
    g.tap(K.KEY_L, hold=2, wait=30)
    assert state(g) == STATES['EVENT'], ('L goes back', state(g))
    g.shot('compendium_event')
    got = relearner_moves(g)
    want = event_moves('SPECIES_PIKACHU')
    assert {move_id('MOVE_FLY'), move_id('MOVE_TEETER_DANCE')} <= want, want
    assert got == want, (got, want)
    print('ok  R/L cycle level/egg/tutor/event tabs; Pikachu event tab = Fly + Teeter Dance')

    fly = move_id('MOVE_FLY')
    base = g.u32(g.syms['sMoveRelearnerStruct'])
    row = [g.u16(base + MOVES_OFFSET + 2 * i) for i in range(len(want))].index(fly)
    for _ in range(row):
        g.tap(K.KEY_DOWN)
    g.tap(K.KEY_A, hold=2, wait=60)            # "Teach Fly?"
    g.tap(K.KEY_A, hold=2, wait=60)            # YES
    for _ in range(20):                        # "learned Fly!"
        g.tap(K.KEY_A, hold=2, wait=20)
        if in_relearner(g) and relearner_moves(g) == want - {fly}:
            break
    assert in_relearner(g), 'Compendium closed after teaching'
    assert state(g) == STATES['EVENT']
    assert relearner_moves(g) == want - {fly}, relearner_moves(g)
    g.shot('compendium_after_fly')
    print('ok  Fly taught from the event tab; list refreshed without leaving')

    for _ in range(len(want) + 1):
        g.tap(K.KEY_DOWN)
    g.tap(K.KEY_A, hold=2, wait=60)            # CANCEL -> give up?
    g.tap(K.KEY_A, hold=2, wait=90)            # YES
    for _ in range(300):
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            break
        g.tap(K.KEY_B, hold=2, wait=12)
    else:
        raise AssertionError(g.shot('compendium_stuck_close'))
    assert callback2(g) == g.syms['CB2_Overworld'] & ~1
    print('ok  backing out returns to the field')

    # Gen 3 events: Wish on DROWZEE and KANGASKHAN. FRLG + Emerald level-up
    # lists joined: NIDOKING's FRLG Megahorn (Lv 43) is a level-up move.
    wish, megahorn = move_id('MOVE_WISH'), move_id('MOVE_MEGAHORN')
    for species, level, tab, move in (('SPECIES_DROWZEE', 5, 'EVENT', wish),
                                      ('SPECIES_KANGASKHAN', 5, 'EVENT', wish),
                                      ('SPECIES_NIDOKING', 50, 'LEVEL_UP', megahorn)):
        slot = give_mon(g, species, level)
        if tab == 'LEVEL_UP':
            # A Lv 50 mon already knows its last four level-up moves; give it
            # four Lv 1 moves so the later ones show up to relearn.
            setmove = opcode(g, 'setmonmove')
            begin_code(g, b''.join(setmove + bytes([slot, i]) + struct.pack('<H', move_id(mv))
                                   for i, mv in enumerate(('MOVE_PECK', 'MOVE_LEER', 'MOVE_POISON_STING',
                                                           'MOVE_FOCUS_ENERGY'))) + opcode(g, 'end'))
            g.frame(30)
        open_compendium(g, slot)
        got = tab_moves(g, STATES[tab])
        g.shot(f'compendium_{species.lower()}')
        assert move in got, (species, tab, sorted(got))
        close_compendium(g)
        print(f'ok  {species} lists {tab.lower()} move {move}')


if __name__ == '__main__':
    main()
