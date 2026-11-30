#!/usr/bin/env python3
"""Town-by-town engine tests for the primary ROM.

Injects scripts into the engine's ordinary field script context to isolate
chapter preconditions. It does not emulate script opcodes in Python. Travel
tests use actual warp scripts, then inspect map collision and fresh frames.
Victory-callback tests are explicitly separate from battle-start checks.
"""
import argparse
import json
from pathlib import Path
import re
import os
import subprocess
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from walklib import GBA, K, assert_test_player, boot_test_game, pox_virtual_flag_addr
from walk_leg1 import find_path_elev, navigate

ROOT = Path(__file__).resolve().parents[2]
NM = os.path.join(os.environ.get('DEVKITARM', os.path.expanduser('~/devkitpro/opt/devkitpro/devkitARM')), 'bin/arm-none-eabi-nm')


class StoryGame(GBA):
    def __init__(self, build='', spawn=None):
        rom = ROOT / ('pokeemerald' + ('-'+build if build else '') + '.gba')
        super().__init__(str(rom))
        result = subprocess.check_output([NM, '-S', str(rom.with_suffix('.elf'))], text=True)
        self.syms = {}
        self.sizes = {}
        for line in result.splitlines():
            m = re.match(r'([0-9a-f]+) ([0-9a-f]+) \w (\S+)$', line)
            if m:
                self.syms[m[3]] = int(m[1],16)
                self.sizes[m[3]] = int(m[2],16)
            else:
                m = re.match(r'([0-9a-f]+) \w (\S+)$', line)
                if m:
                    self.syms[m[2]] = int(m[1],16)
        self.defs = {}
        for header in ['flags.h','plastic_ox_flags.h','plastic_ox_story.h','opponents.h']:
            for name, value in re.findall(r'^#define (\w+)\s+([^\n]+)', (ROOT/'include/constants'/header).read_text(), re.M):
                self.defs[name] = value.split('//')[0].strip()
        self.defs['SYSTEM_FLAGS']='0x860'
        boot_test_game(self)
        assert_test_player(self)
        if spawn is not None:
            self.warp(*spawn)
        self.set_text_speed_fast()
        # Deterministic topology/story tests must not be interrupted by random
        # battles now that the alpha region has real encounter tables.
        if 'sWildEncountersDisabled' in self.syms:
            self.write(self.syms['sWildEncountersDisabled'], 1)

    def symbol_address(self, name):
        return self.syms[name] if hasattr(self,'syms') and name in self.syms else super().symbol_address(name)

    def const(self, name):
        if isinstance(name,int):
            return name
        expr=self.defs[name]
        for token in set(re.findall(r'\b[A-Z_]\w*\b',expr)):
            expr=re.sub(r'\b'+token+r'\b',str(self.const(token)),expr)
        assert re.fullmatch(r'[0-9a-fA-FxX()+ \-]+',expr), expr
        return eval(expr,{'__builtins__':{}})

    def write(self, addr, value, width=1):
        seg, off=self._seg(addr)
        getattr(seg,'u'+str(width*8))[off]=value

    def flag(self,name,value=None):
        f=self.const(name)
        addr=pox_virtual_flag_addr(self.u32(self.syms['gSaveBlock3Ptr']),self.sizes['gSaveblock3'],f)
        if addr is None:
            addr=int(self.state()['ptr'],16)+0x1270+f//8
        if value is not None:
            self.write(addr,(self.u8(addr)&~(1<<(f%8))) | (bool(value)<<(f%8)))
        return bool(self.u8(addr)&(1<<(f%8)))

    def count(self):
        return self.u8(self.syms['gPartiesCount'])

    def party_species(self,idx=0):
        stride=self.sizes['gParties']//24
        mon=self.syms['gParties']+idx*stride
        return self.box_species(mon)

    def box_species(self,mon):
        stride=self.sizes['gParties']//24
        personality=self.u32(mon)
        offset=self.u8(self.syms['sSubstructOffsets']+personality%24)
        block=(stride-32-20)//4
        word=self.u32(mon+32+block*offset)^personality^self.u32(mon+4)
        assert self.u8(mon+19)&7 == 2, 'Bad Egg/empty/egg party slot'
        return word&2047

    def box_ivs(self, mon):
        stride = self.sizes['gParties'] // 24
        personality = self.u32(mon)
        offset = self.u8(self.syms['sSubstructOffsets'] + 3 * 24 + personality % 24)
        block = (stride - 32 - 20) // 4
        word = self.u32(mon + 32 + block * offset + 4) ^ personality ^ self.u32(mon + 4)
        return [(word >> (5 * stat)) & 31 for stat in range(6)]

    def begin(self,name):
        if name in ('Pox_Treecko','Pox_Squirtle','Pox_Cyndaquil','Pox_Elm','Pox_Birch') and (self.state()['group'],self.state()['num']) != (38,3):
            self.warp('PalletTown_ProfessorOaksLab_Frlg',9,5)
            for _ in range(600):
                if self.u8(self.syms['sGlobalScriptContextStatus'])==2:
                    break
                self.tap(K.KEY_A,hold=2,wait=10)
        assert self.u8(self.syms['sGlobalScriptContextStatus'])==2, 'previous field script still active'
        ctx=self.syms['sGlobalScriptContext']
        for i in range(self.sizes['sGlobalScriptContext']):
            self.write(ctx+i,0)
        self.write(ctx+1,1)
        self.write(ctx+8,self.syms[name] if isinstance(name,str) else name,4)
        self.write(ctx+92,self.syms['gScriptCmdTable'],4)
        self.write(ctx+96,self.syms['gScriptCmdTableEnd'],4)
        self.write(self.syms['sGlobalScriptContextStatus'],0)
        self.write(self.syms['sLockFieldControls'],1)

    def warp(self,mapname,x,y):
        groups=json.loads((ROOT/'data/maps/map_groups.json').read_text())
        for i,group in enumerate(groups['group_order']):
            if mapname in groups[group]:
                groupid,num=i,groups[group].index(mapname)
                break
        # Short-lived bytecode in the text work buffer; consumed before map
        # loading or NPC dialogue can reuse that buffer.
        ptr=self.syms['gStringVar4']
        code=bytes([0x39,groupid,num,255])+struct.pack('<HH',x,y)+bytes([0x27,2])
        for i,b in enumerate(code):
            self.write(ptr+i,b)
        self.run(ptr)
        assert (self.state()['group'],self.state()['num'])==(groupid,num)

    def run(self,name,limit=3600,gift_positions=None):
        seen=set()
        self.begin(name)
        for i in range(limit//12):
            self.tap(K.KEY_A,hold=2,wait=10)
            for label,expected in (gift_positions or {}).items():
                if label not in seen and self.u32(self.syms['sGlobalScriptContext']+100)==self.syms[label]:
                    actual=(self.state()['x'],self.state()['y'])
                    assert actual==expected,(label,actual,expected)
                    seen.add(label)
            if self.u8(self.syms['sGlobalScriptContextStatus'])==2:
                assert seen==set(gift_positions or {}), ('missing gift explanations',seen)
                self.frame(180)
                return
        raise AssertionError('script did not finish: '+name+' '+self.describe())


def starter_tests():
    for name,species in [('Treecko',252),('Squirtle',7),('Cyndaquil',155)]:
        g=StoryGame()
        assert g.flag('FLAG_POX_TRIGGERS_ENABLED')
        g.flag('FLAG_POX_LAB_INTRO',True)
        x,y=dict(Treecko=(8,3),Squirtle=(9,5),Cyndaquil=(11,4))[name]
        g.warp('PalletTown_ProfessorOaksLab_Frlg',x,y)
        g.run('Pox_'+name,gift_positions={'Pox_Text_Assignment':(6,5),
              'Pox_Text_ElmExpAll':(5,5),'Pox_Text_ElmTMs':(7,5)})
        assert g.count()==1 and g.party_species()==species,(name,g.count(),g.party_species())
        for ball in ['Treecko','Squirtle','Cyndaquil']:
            assert g.flag('FLAG_POX_HIDE_'+ball.upper()+'_BALL') == (ball == name)
        def visible_balls():
            base=g.syms['gObjectEvents']
            stride=g.sizes['gObjectEvents']//16
            return {g.u8(base+i*stride+8) for i in range(16)
                    if g.u8(base+i*stride)&1 and g.u8(base+i*stride+8) in (5,6,7)}
        expected={5,6,7}-{dict(Treecko=5,Squirtle=6,Cyndaquil=7)[name]}
        assert visible_balls()==expected, (name,visible_balls())
        g.warp('PalletTown_Frlg',16,14)
        g.warp('PalletTown_ProfessorOaksLab_Frlg',6,6)
        assert visible_balls()==expected, 'chosen ball returned on reentry'
        assert g.flag('FLAG_POX_LAB_INTRO')
        assert g.flag('FLAG_POX_STORY_STARTER') and g.flag('FLAG_SYS_POKEDEX_GET')
        assert g.flag('FLAG_POX_STARTER_SUPPLIES')
        assert g.flag('FLAG_POX_ELM_EXP_ALL')
        assert g.flag('FLAG_POX_ELM_TMS')
        pocket_size = g.sizes['gBagPockets'] // 5
        ball_slots = g.u32(g.syms['gBagPockets'] + pocket_size)
        balls = {g.u16(ball_slots + 4 * i): g.u16(ball_slots + 4 * i + 2) for i in range(64)}
        empty_quantity = next(g.u16(ball_slots + 4 * i + 2) for i in range(64) if g.u16(ball_slots + 4 * i) == 0)
        assert balls.get(1,0) ^ empty_quantity == 5, 'Oak did not give five Poke Balls'
        pocket = g.syms['gBagPockets'] + 2 * (g.sizes['gBagPockets'] // 5)
        slots = g.u32(pocket)
        tm_items = {g.u16(slots + 4 * i) for i in range(64)}
        assert set(range(582, 632)).issubset(tm_items), 'missing TMs'
        key_pocket = g.syms['gBagPockets'] + 4 * (g.sizes['gBagPockets'] // 5)
        key_slots = g.u32(key_pocket)
        key_items = {g.u16(key_slots + 4 * i) for i in range(64)}
        assert 461 in key_items, 'missing EXP Share'
        assert 874 in key_items, 'missing Move Compendium'
        for other in ['Treecko','Squirtle','Cyndaquil','Oak','Elm','Birch']:
            g.run('Pox_'+other)
            assert g.count()==1,'starter duplicated'
        print(name+': correct species, no duplicates, introduction, Pokedex and supplies PASS',flush=True)

    g=StoryGame()
    g.begin('Pox_Squirtle')
    for _ in range(600):
        g.tap(K.KEY_B,hold=2,wait=10)
        if g.u8(g.syms['sGlobalScriptContextStatus'])==2:
            break
    else:
        raise AssertionError('declining starter did not release controls')
    assert g.count()==0 and not g.flag('FLAG_POX_STORY_STARTER')
    assert not any(g.flag('FLAG_POX_HIDE_'+ball+'_BALL') for ball in ['TREECKO','SQUIRTLE','CYNDAQUIL'])
    g.run('Pox_Cyndaquil')
    assert g.party_species()==155
    print('Decline leaves every starter available; another choice succeeds PASS',flush=True)

    g=StoryGame()
    g.warp('PalletTown_ProfessorOaksLab_Frlg',6,11)
    for _ in range(600):
        g.tap(K.KEY_A,hold=2,wait=10)
        if g.flag('FLAG_POX_LAB_INTRO') and g.u8(g.syms['sGlobalScriptContextStatus'])==2:
            break
    else:
        raise AssertionError('lab entrance introduction did not finish')
    assert g.count()==0,'lab entrance forced a starter'
    assert (g.state()['x'], g.state()['y']) == (6, 5), 'player did not approach Oak'
    data=json.loads((ROOT/'data/maps/PalletTown_ProfessorOaksLab_Frlg/map.json').read_text())
    story_objects = {obj['script']: obj for obj in data['object_events'] if obj['script'].startswith('Pox_')}
    assert (story_objects['Pox_Oak']['x'],story_objects['Pox_Oak']['y']) == (6,4)
    assert (story_objects['Pox_Elm']['x'],story_objects['Pox_Elm']['y']) == (5,4)
    assert (story_objects['Pox_Birch']['x'],story_objects['Pox_Birch']['y']) == (7,4)
    assert story_objects['Pox_Elm']['flag'] == 'FLAG_POX_ELM_EXP_ALL'
    assert story_objects['Pox_Birch']['flag'] == 'FLAG_POX_ELM_TMS'
    assert all(story_objects['Pox_'+name]['flag'] == 'FLAG_POX_HIDE_'+name.upper()+'_BALL' for name in ['Treecko','Squirtle','Cyndaquil'])
    for obj in data['object_events']:
        if obj['script'] in ['Pox_Oak','Pox_Elm','Pox_Birch','Pox_Treecko','Pox_Squirtle','Pox_Cyndaquil']:
            ox,oy=obj['x'],obj['y']
            path=find_path_elev(g,lambda x,y,_w,_h:abs(x-ox)+abs(y-oy)==1)
            assert path,('unreachable lab actor',obj['script'])
    navigate(g,(9,5))
    g.tap(K.KEY_UP,hold=2,wait=12)
    for _ in range(600):
        g.tap(K.KEY_A,hold=2,wait=10)
        if g.flag('FLAG_POX_STARTER_SUPPLIES') and g.u8(g.syms['sGlobalScriptContextStatus'])==2:
            break
    assert g.count()==1 and g.party_species()==7,'middle ball must give Squirtle'
    assert g.flag('FLAG_POX_ELM_EXP_ALL') and g.flag('FLAG_POX_ELM_TMS'), 'visiting professors did not finish their gifts'
    g.shot('pallet_lab_starter.png')
    g.warp('PalletTown_Frlg',16,14)
    g.warp('PalletTown_ProfessorOaksLab_Frlg',6,11)
    assert g.u8(g.syms['sGlobalScriptContextStatus'])==2,'introduction replayed'
    assert g.count()==1
    for exit_x in (5, 6, 7):
        g.warp('PalletTown_ProfessorOaksLab_Frlg',exit_x,11)
        g.hold(K.KEY_DOWN,120)
        g.frame(180)
        assert (g.state()['group'],g.state()['num'])==(75,0),('lab exit failed',exit_x,g.describe())
        assert g.bottom_whiteness() < 0.95,('lab exit remained blank',exit_x,g.hash())
    print('Lab entry, every professor/ball reachable, physical middle-ball choice, all three exits PASS',flush=True)

    g=StoryGame()
    g.run('Pox_Squirtle')
    mon=g.syms['gParties']
    max_hp=g.u16(mon+0x58)
    g.write(mon+0x56,1,2)
    g.run('PalletTown_PlayersHouse_1F_EventScript_Mom')
    assert g.var(0x40FF)==1 and g.u16(mon+0x56)==1, 'Mom healed during her first conversation'
    g.run('PalletTown_PlayersHouse_1F_EventScript_Mom')
    assert g.u16(mon+0x56)==max_hp, 'Mom did not heal on a later conversation'
    daisy=(ROOT/'data/maps/PalletTown_RivalsHouse_Frlg/scripts.inc').read_text()
    assert "My TOWN MAP doesn't work" in daisy
    print('Mom first talk is dialogue-only, later healing works, and Daisy reports her broken map PASS',flush=True)


def iv_tests():
    g=StoryGame()
    stride=g.sizes['gParties']//24
    def opcode(native):
        table=g.syms['gScriptCmdTable']
        for i in range((g.syms['gScriptCmdTableEnd']-table)//4):
            if g.u32(table+i*4)&~0x02000001 == g.syms[native]&~1:
                return i
        raise AssertionError('missing opcode: '+native)
    def bytecode(code):
        ptr=g.syms['gStringVar4']
        for i,b in enumerate(code+bytes([2])):
            g.write(ptr+i,b)
        g.run(ptr)
    # Explicit IVs must survive the ordinary ROM's individual stat setter.
    code=bytes([opcode('ScrCmd_callnative')])+struct.pack('<I',g.syms['ScrCmd_createmon']|1)
    code+=struct.pack('<BBHHI',0,6,7,5,sum(1<<i for i in range(11,17)))
    code+=struct.pack('<6H',0,0,0,0,0,0)
    bytecode(code)
    assert g.party_species()==7 and g.box_ivs(g.syms['gParties'])==[0]*6
    bytecode(bytes([opcode('ScrCmd_giveegg')])+struct.pack('<H',155))
    assert g.count()==2
    assert g.u8(g.syms['gParties']+stride+19)&4,'gift is not an egg'
    print('Explicit zero-IV gift respected; egg creation succeeds: PASS',flush=True)

    # Scripted wild encounters, including both slots of doubles, start perfect.
    for species2 in (0, 155):
        bytecode(bytes([opcode('ScrCmd_setwildbattle')])
                 + struct.pack('<HBHHBH', 7, 5, 0, species2, 5, 0))
        for slot in range(2 if species2 else 1):
            assert g.box_ivs(g.syms['gParties']+(6+slot)*stride)==[31]*6
    print('Single and double scripted wild encounters start with perfect IVs: PASS',flush=True)

    g.flag('FLAG_POX_STORY_STARTER',True)
    g.flag('FLAG_POX_STORY_ILEX',True)
    data=json.loads((ROOT/'data/maps/RustboroCity_Gym/map.json').read_text())
    obj=next(o for o in data['object_events'] if o['script']=='Pox_Roxanne')
    g.warp('RustboroCity_Gym',obj['x'],obj['y']+1)
    g.tap(K.KEY_UP,hold=2,wait=12)
    for _ in range(300):
        g.tap(K.KEY_A,hold=2,wait=10)
        if g.u32(g.syms['gBattleTypeFlags'])&8:
            break
    else:
        raise AssertionError('IV test trainer battle did not start')
    g.frame(240)
    count=g.u8(g.syms['gPartiesCount']+1)
    expected = [[30,31,31,31,30,31], [31,30,31,31,31,30],
                [31,2,30,31,31,31], [31,2,31,31,30,31],
                [31,31,31,30,31,30], [31]*6]
    assert count==len(expected)
    for slot, ivs in enumerate(expected):
        assert g.box_ivs(g.syms['gParties']+(6+slot)*stride)==ivs
    print('Trainer custom Hidden Power spreads and default perfect IVs preserved: PASS',flush=True)


def gift_tests():
    g=StoryGame()
    g.run('Pox_Treecko')
    for name,prereqs in [('Family',[]),('Kimono',['FLAG_POX_KIMONO_'+s for s in ['VAPOREON','JOLTEON','FLAREON','ESPEON','UMBREON']]),('Cottage',[]),('Fuji',['FLAG_POX_STORY_FUJI']),('Space',['FLAG_POX_STORY_SPACE_CENTER'])]:
        if prereqs:
            count=g.count()
            g.run('Pox_'+name)
            assert g.count()==count and not g.flag('FLAG_POX_GIFT_'+name.upper())
        for f in prereqs:
            g.flag(f,True)
        count=g.count()
        g.run('Pox_'+name)
        assert g.count()==count+1 and g.party_species(count)==133,name
        g.run('Pox_'+name)
        assert g.count()==count+1,'repeat gift: '+name
        print(name+': prerequisites and one-time Eevee PASS',flush=True)
    storage=g.u32(g.syms['gPokemonStoragePtr'])+4
    g.flag('FLAG_POX_GIFT_SPACE',False)
    g.run('Pox_Space')
    assert g.count()==6 and g.box_species(storage)==133 and g.flag('FLAG_POX_GIFT_SPACE')
    boxsize=g.sizes['gParties']//24-20
    sample=[g.u8(g.syms['gParties']+i) for i in range(boxsize)]
    for slot in range(14*30):
        for i,b in enumerate(sample):
            g.write(storage+slot*boxsize+i,b)
    g.flag('FLAG_POX_GIFT_SPACE',False)
    g.run('Pox_Space')
    assert not g.flag('FLAG_POX_GIFT_SPACE') and g.count()==6
    print('Full party sends Eevee to PC; full PC leaves gift retryable: PASS',flush=True)
    g.flag('FLAG_POX_STORY_STARTER',False)
    g.run('Pox_Cyndaquil')
    assert not g.flag('FLAG_POX_STORY_STARTER') and g.count()==6
    for i in range(boxsize):
        g.write(storage+i,0)
    g.run('Pox_Cyndaquil')
    assert g.flag('FLAG_POX_STORY_STARTER') and g.box_species(storage)==155
    print('Full storage preserves starter choice; freeing a PC slot permits retry PASS',flush=True)



def gate_tests():
    groups=json.loads((ROOT/'data/maps/map_groups.json').read_text())
    ids={m:(i,j) for i,group in enumerate(groups['group_order']) for j,m in enumerate(groups[group])}
    def location(g):
        return g.state()['group'],g.state()['num']

    for space in [False,True]:
        for bruno,silph in [(False,False),(True,False),(False,True),(True,True)]:
            g=StoryGame()
            g.run('Pox_Treecko')
            g.flag('FLAG_POX_STORY_SPACE_CENTER',space)
            g.flag('FLAG_BADGE07_GET',bruno)
            g.flag('FLAG_POX_STORY_SILPH',silph)
            initial=location(g)
            g.run('Pox_BlackthornRoad')
            # v7 uses the physical Route 34 -> Route 115 -> Meteor Falls chain;
            # this Saffron actor is directions, not a legacy teleport.
            assert location(g)==initial,(space,bruno,silph,g.describe())
            g.warp('BlackthornCity_hns',16,29)
            initial=location(g)
            g.run('Pox_ClairGuide')
            assert location(g)==(ids['PlasticOx_ClairGym'] if space else initial)
            assert not g.flag('FLAG_BADGE08_GET')
            if not space:
                g.run('Pox_Clair')
                assert not g.u32(g.syms['gBattleTypeFlags']),'Clair started before Space Center'
            else:
                # Interact with the actual gym actor, not its reward callback.
                data=json.loads((ROOT/'data/maps/PlasticOx_ClairGym/map.json').read_text())
                obj=next(o for o in data['object_events'] if o['script']=='Pox_Clair')
                g.warp('PlasticOx_ClairGym',obj['x'],obj['y']+1)
                g.tap(K.KEY_UP,hold=2,wait=12)
                for _ in range(300):
                    g.tap(K.KEY_A,hold=2,wait=10)
                    if g.u32(g.syms['gBattleTypeFlags'])&8:
                        break
                else:
                    raise AssertionError(f'Clair unavailable: Bruno={bruno}, Silph={silph}')
                g.frame(180)
                assert g.u16(g.syms['gTrainerBattleParameter']+2)==g.const('TRAINER_PLASTIC_OX_CLAIR')
                assert not g.flag('FLAG_BADGE08_GET'),'badge awarded before victory'
                if not bruno and not silph:
                    g.frame(600)  # Let the trainer transition finish before capturing evidence.
                    g.shot('story_clair_open_ou.png')
            print(f'Northern OU travel/guide/battle SpaceCenter={space}, Bruno={bruno}, Silph={silph}: PASS',flush=True)

    g=StoryGame()
    for i in range(1,9):
        g.flag(f'FLAG_BADGE{i:02}_GET',i!=7)
    g.flag('FLAG_POX_STORY_SILPH',False)
    g.warp('EcruteakCity_hns',9,34)
    before=location(g)
    g.run('PoxRegion_ecruteak_league_a')
    assert location(g)==before,'Clair before Bruno bypassed the eight-badge League check'
    g.flag('FLAG_BADGE07_GET',True)
    g.run('PoxRegion_ecruteak_league_a')
    assert location(g)==ids['PlasticOx_VictoryRoad']
    print('Clair before Bruno: League closed with seven badges, open with all eight PASS',flush=True)
    g=StoryGame()
    for name,flag in [('Morty','FLAG_BADGE03_GET'),('Blaine','FLAG_BADGE05_GET'),('SilphCore','FLAG_POX_STORY_SILPH'),('Archive3','FLAG_POX_STORY_MANSION')]:
        g.run('Pox_'+name)
        assert not g.flag(flag),name+' skipped prerequisites'
    print('Out-of-order objectives remain incomplete: PASS',flush=True)


def battle_tests():
    source=(ROOT/'data/scripts/plastic_ox_story.inc').read_text()
    for name in ['Roxanne','Whitney','Morty','Winona','Blaine','TateLiza','Bruno','Clair','TowerGrunt1','Giovanni']:
        g=StoryGame()
        g.run('Pox_Treecko')
        body=source.split('Pox_'+name+'::')[1].split('\nPox_')[0]
        for f in re.findall(r'goto_if_unset (FLAG_\w+)',body):
            g.flag(f,True)
        completion=re.search(r'goto_if_set (FLAG_\w+)',body)[1]
        maps=[(p.parent.name,json.loads(p.read_text())) for p in (ROOT/'data/maps').glob('*/map.json')]
        # Line-of-sight trainers (the 7F tower Rockets) keep the story script
        # behind a PoxLavender_<name>Sight label that opens with trainerbattle.
        scripts={'Pox_'+name,'PoxLavender_'+name+'Sight'}
        mapname,data=next((n,d) for n,d in maps if any(o.get('script') in scripts for o in d.get('object_events',[])))
        obj=next(o for o in data['object_events'] if o.get('script') in scripts)
        g.warp(mapname,obj['x'],obj['y']+1)
        g.tap(K.KEY_UP,hold=2,wait=12)
        for i in range(300):
            g.tap(K.KEY_A,hold=2,wait=10)
            if g.u32(g.syms['gBattleTypeFlags'])&8:
                break
        else:
            g.shot('story_battle_failed_'+name+'.png')
            raise AssertionError('trainer battle never started: '+name+' '+g.describe())
        g.frame(180)
        trainer_id=g.u16(g.syms['gTrainerBattleParameter']+2)
        assert trainer_id==g.const('TRAINER_PLASTIC_OX_'+name.upper()),(name,trainer_id)
        assert not g.flag(completion),'reward granted before victory: '+name
        if name=='TateLiza':
            # The twins battle singles; their Gym trainers battle doubles.
            assert not g.u32(g.syms['gBattleTypeFlags'])&1,'twins should battle singles'
        g.shot('story_battle_'+name+'.png')
        print(name+': correct trainer battle, reward awaits victory PASS',flush=True)


def callback_tests():
    source=(ROOT/'data/scripts/plastic_ox_story.inc').read_text()
    g=StoryGame()
    g.run('Pox_Treecko')
    for name in ['Roxanne','Whitney','Morty','Winona','Blaine','TateLiza','Bruno','Clair','MoonGrunt1','MoonGrunt2','TowerGrunt1','TowerGrunt2','Giovanni']:
        body=source.split('Pox_'+name+'_Won::')[1].split('\nPox_')[0]
        completion=re.search(r'setflag (FLAG_\w+)',body)[1]
        if name == 'Blaine':
            # Item fanfare sub-scripts are covered by interactive story play;
            # this isolated callback check only validates the badge callback.
            g.begin('Pox_'+name+'_Won')
            for _ in range(300):
                if g.flag(completion):
                    break
                g.tap(K.KEY_A,hold=2,wait=10)
            else:
                raise AssertionError('Blaine victory callback did not set its badge')
            assert g.flag(completion),name
            g=StoryGame()
            g.run('Pox_Treecko')
            continue
        else:
            g.run('Pox_'+name+'_Won')
        assert g.flag(completion),name
    print('Victory callback rewards: badges, Mansion Key, Rocket flags PASS (callbacks isolated)',flush=True)


def travel_tests():
    g=StoryGame()
    g.run('Pox_Treecko')
    for f in g.defs:
        if f.startswith('FLAG_POX_') and not any(s in f for s in ['HIDE','GIFT','ENTEI']):
            g.flag(f,True)
    for i in range(1,9):
        g.flag(f'FLAG_BADGE{i:02}_GET',True)
    manifest=json.loads((ROOT/'plastic_ox/alpha/story_manifest.json').read_text())
    groups=json.loads((ROOT/'data/maps/map_groups.json').read_text())
    ids={m:(i,j) for i,group in enumerate(groups['group_order']) for j,m in enumerate(groups[group])}
    sources=(ROOT/'data/scripts/plastic_ox_story.inc').read_text()
    maps={json.loads(p.read_text())['id']:p.parent.name for p in (ROOT/'data/maps').glob('*/map.json')}
    # v7 road actors give directions through physical connections. Only
    # interior guides and the League continuation scripts intentionally warp.
    selected=['LeagueContinue','LeagueEntry']
    selected += [e['script'][4:] for e in manifest['events'] if e['script'].endswith('Guide') and e['script'][4:] not in selected]
    for name in selected:
        body=sources.split('Pox_'+name+'::')[1].split('\nPox_')[0]
        match=re.search(r'warp (\w+), (\d+), (\d+)',body)
        if not match:
            continue
        dest=maps[match[1]]
        # Individual flag setup isolates access/geometry from battle completion.
        for required in re.findall(r'goto_if_unset (FLAG_\w+)',body):
            g.flag(required,True)
        g.run('Pox_'+name)
        assert (g.state()['group'],g.state()['num'])==ids[dest],(name,g.describe(),dest)
        x,y=g.state()['x'],g.state()['y']
        assert g.collision_at(x,y)[0]==0,(name,'solid landing',x,y)
        assert any(g.collision_at(x+dx,y+dy)[0]==0 for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]),(name,'isolated landing')
        g.shot('story_'+name+'.png')
        print(name+': '+g.describe()+' PASS',flush=True)
        if dest=='PlasticOx_ClairGym':
            # CLAIR's lava hall: her dais is behind four bridges that the player
            # lowers on foot (test_blackthorn_gym.py walks them). Lower them all
            # and reload so the reachability check sees the finished floor.
            g.setvar(0x4091,4)   # VAR_POX_BLACKTHORN_GYM_STATE
            g.warp(dest,x,y)
            g.frame(60)
        if dest.startswith('PlasticOx_'):
            data=json.loads((ROOT/'data/maps'/dest/'map.json').read_text())
            for obj in data['object_events']:
                if obj['script']=='0x0':
                    continue   # scenery (the dragons on CLAIR's ledges), not an NPC
                ox,oy=obj['x'],obj['y']
                path=find_path_elev(g,lambda x,y,_w,_h:abs(x-ox)+abs(y-oy)==1)
                assert path,(dest,'unreachable NPC',obj['script'],ox,oy)
            exit_obj=next((o for o in data['object_events'] if o['script']=='Pox_'+dest[10:]+'Exit'),None)
            if exit_obj is None:
                # Halls with a real door back to town (CLAIR's) have no exit guide.
                assert data['warp_events'],(dest,'neither an exit guide nor a door')
                print(dest+': every NPC approachable; leaves by its own door PASS',flush=True)
                continue
            ox,oy=exit_obj['x'],exit_obj['y']
            path=find_path_elev(g,lambda x,y,_w,_h:abs(x-ox)+abs(y-oy)==1)
            navigate(g,path[-1])
            x,y=path[-1]
            key={(0,-1):K.KEY_UP,(0,1):K.KEY_DOWN,(-1,0):K.KEY_LEFT,(1,0):K.KEY_RIGHT}[(ox-x,oy-y)]
            g.tap(key,hold=2,wait=12)
            for _ in range(120):
                g.tap(K.KEY_A,hold=2,wait=10)
                if (g.state()['group'],g.state()['num'])!=ids[dest]:
                    g.frame(180)
                    break
            else:
                raise AssertionError('exit guide did not return player: '+dest)
            print(dest+': every NPC approachable; walked to and used return guide PASS',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('suite',choices=['starters','ivs','gifts','gates','travel','battles','callbacks','all'],default='all',nargs='?')
    args=parser.parse_args()
    for name,fn in [('starters',starter_tests),('ivs',iv_tests),('gifts',gift_tests),('gates',gate_tests),('travel',travel_tests),('battles',battle_tests),('callbacks',callback_tests)]:
        if args.suite in [name,'all']:
            fn()
