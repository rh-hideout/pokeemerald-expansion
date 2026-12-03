#!/usr/bin/env python3
"""Battle moves that once hung the game, played in mGBA.

* Charge: the player's POKeMON and a wild POKeMON (every move slot Charge)
  both use Charge for several turns; the battle must keep returning to the
  action menu (no hang in the effect script or the animation).
* Weather indicator: after Sandstorm, the action menu shows the weather
  indicator (B_SHOW_WEATHER_INDICATOR) instead of a per-turn weather line.
"""
import struct
import sys

from pox_fixtures import game, shot
from test_sudowoodo_v1 import const, opcode, begin_code, in_overworld
from walklib import K


def start_wild(g, species, level):
    begin_code(g, opcode(g, 'setwildbattle') + struct.pack('<HBHHBH', species, level, 0, 0, 0, 0)
               + opcode(g, 'dowildbattle') + opcode(g, 'releaseall') + opcode(g, 'end'))
    for _ in range(600):
        g.frame(10)
        if g.u32(g.syms['gBattleTypeFlags']):
            return
    raise AssertionError('wild battle did not start')


def use_move_turns(g, move, turns, foe_move=None, timeout=6000, hp=500, item=None):
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    base = g.syms['gBattleMons']
    done, frames, waiting = 0, 0, True
    while done < turns:
        if frames > timeout:
            shot(g, 'battle_moves_hang')
            raise AssertionError(f'battle hung using move {move} (turn {done + 1})')
        if g.controller('HandleInputChooseAction'):
            for b, m in ((0, move), (1, foe_move or move)):
                mon = base + b * lay[6]
                for slot in range(4):
                    g.write(mon + lay[7] + slot * 2, m, 2)
                    g.write(mon + lay[12] + slot, 30)
                g.write(mon + lay[10], hp, 2)
                if item is not None:
                    g.write(mon + lay[8], item, 2)
                g.write(mon + lay[11], 500, 2)
            if not waiting:
                done += 1
                frames = 0
                if done >= turns:
                    break
            waiting = False
            g.write(g.syms['gActionSelectionCursor'], 0)
            g.tap(K.KEY_A, hold=1, wait=4)
        elif g.controller('HandleInputChooseMove'):
            g.write(g.syms['gMoveSelectionCursor'], 0)
            g.tap(K.KEY_A, hold=1, wait=4)
        else:
            g.tap(K.KEY_A, hold=1, wait=4)
        frames += 5
    return done


def weather_indicator_active(g):
    func = g.syms['Task_WeatherIndicatorHandler'] | 1
    for t in range(16):
        task = g.syms['gTasks'] + t * 40
        if g.u8(task + 4) and (g.u32(task) | 1) == func:
            return True
    return False


def field_info_sprites(g):
    """Sprite ids of the Spikes (player, foe) and Leftovers (player, foe) indicators; None when hidden."""
    func = g.syms['Task_FieldInfoIndicators'] | 1
    for t in range(16):
        task = g.syms['gTasks'] + t * 40
        if g.u8(task + 4) and (g.u32(task) | 1) == func:
            ids = [g.u16(task + 8 + i * 2) for i in range(4)]
            return [None if i == 64 else i for i in ids]
    return [None] * 4


def main():
    g = game()
    charge = const('MOVE_CHARGE', 'moves.h')
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    turns = use_move_turns(g, charge, 4)
    print(f'PASS Charge used by player and wild foe for {turns} turns without hanging', flush=True)

    g = game()
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    use_move_turns(g, const('MOVE_SANDSTORM', 'moves.h'), 2, foe_move=charge)
    assert g.u32(g.syms['gBattleWeather']), 'Sandstorm did not set battle weather'
    g.frame(40)  # let the indicator slide in
    shot(g, 'battle_weather_indicator')
    assert weather_indicator_active(g), 'no weather indicator on the action menu during Sandstorm'
    print('PASS weather indicator shown on the action menu during Sandstorm', flush=True)

    g = game()
    spikes, leftovers = const('MOVE_SPIKES', 'moves.h'), const('ITEM_LEFTOVERS', 'items.h')
    start_wild(g, const('SPECIES_PIKACHU', 'species.h'), 30)
    use_move_turns(g, charge, 2)
    s = field_info_sprites(g)
    print('before Spikes:', s, flush=True)
    assert s[0] is None and s[1] is None and s[3] is None, f'indicators shown with no Spikes and no revealed foe item: {s}'
    # Full HP: Leftovers never heals, so the foe's item stays hidden.
    use_move_turns(g, spikes, 2, item=leftovers)
    g.frame(10)
    shot(g, 'battle_field_info_hidden_foe_item')
    s = field_info_sprites(g)
    assert s[0] is not None and s[1] is not None, f'Spikes indicators missing: {s}'
    assert s[2] is not None, 'no Leftovers indicator for the player\'s own holder'
    assert s[3] is None, 'foe Leftovers shown before it was revealed'
    # Damaged: Leftovers heals at end of turn and becomes public.
    use_move_turns(g, spikes, 3, item=leftovers, hp=300)
    g.frame(10)
    shot(g, 'battle_field_info_indicators')
    s = field_info_sprites(g)
    assert None not in s, f'expected Spikes on both sides and both Leftovers indicators: {s}'
    print('PASS Spikes indicators on both sides; Leftovers shown for the player, for the foe once revealed', flush=True)


if __name__ == '__main__':
    sys.exit(main())
