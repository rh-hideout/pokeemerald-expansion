#!/usr/bin/env python3
"""Continuous D-pad walks through v7 route legs, with one setup warp per leg.

Story completion and HM knowledge are test fixtures, not simulated victories.
After setup, map changes use ordinary player movement only.
"""
import argparse
from collections import deque
import json
import re
import struct
import sys
from pathlib import Path

from test_story import StoryGame,ROOT
from walklib import K
from walk_demo import object_tiles, step_toward
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'alpha'))
from region_geometry import Geometry

KEYS={'N':K.KEY_UP,'S':K.KEY_DOWN,'E':K.KEY_RIGHT,'W':K.KEY_LEFT}
DELTAS={'N':(0,-1),'S':(0,1),'E':(1,0),'W':(-1,0)}
BEHAVIORS=[m[1] for line in (ROOT/'include/constants/metatile_behaviors.h').read_text().splitlines() if (m:=re.match(r'\s*(MB_\w+)\s*,',line))]
GROUPS=json.loads((ROOT/'data/maps/map_groups.json').read_text())
IDS={n:(i,j) for i,k in enumerate(GROUPS['group_order']) for j,n in enumerate(GROUPS[k])}
MAPS={n:json.loads((ROOT/f'data/maps/{n}/map.json').read_text()) for n in IDS}
BYID={d['id']:n for n,d in MAPS.items()}
GEOMETRY={n:Geometry(n,MAPS[n]) for n in IDS}
PORTS={p['id']:p for p in json.loads((ROOT/'plastic_ox/alpha/region_manifest.json').read_text())['transitions']}
LEGS={
 'route2':('CherrygroveCity_hns',(33,1),[
     ('seam','N','Route2_Frlg'),('warp',2),('warp',3),'ilex_route2_north',('warp',3),
     ('seam','N','RustboroCity'),('seam','S','Route2_Frlg'),('warp',0),('warp',1),('warp',0),('warp',1),('seam','S','CherrygroveCity_hns')]),
 'early':('PalletTown_Frlg',(13,10),[
     ('seam','N','Route101'),('seam','N','OldaleTown'),('seam','W','Route29_hns'),('seam','W','CherrygroveCity_hns'),
     ('seam','N','Route2_Frlg'),('warp',2),('warp',3),'ilex_route2_north',('warp',3),('seam','N','RustboroCity'),
     ('seam','N','Route24_hns'),('seam','N','Route25_hns'),('warp',0),('warp',0),('seam','S','Route24_hns'),('seam','S','RustboroCity'),
     'rustboro_route44_a',('warp',0),('warp',0),('warp',3),('warp',3),('warp',7),'route33_goldenrod_a']),
 # Every crossing here is now a real door or seam, not a region_v7 trigger:
 # Goldenrod -> Route 35 gatehouse (warp 14, gate warp 1), Route 35 -> National
 # Park gate -> park -> gate -> Route 36 (warps 2, 1, 2, 3), Ecruteak's east
 # gate to Route 119 (warp 12, gate warp 1). The old goldenrod_route35 /
 # route35_park / park_route36 / ecruteak_route119 trigger ids no longer exist.
 'central':('GoldenrodCity_hns',(28,37),[('warp',14),('warp',1),('warp',2),('warp',1),('warp',2),('warp',3),
     ('seam','N','Route37_hns'),('seam','N','EcruteakCity_hns'),('warp',12),('warp',1),('seam','E','FortreeCity'),('seam','E','Route110'),('seam','S','LavenderTown_hns')]),
 'underground':('LavenderTown_hns',(9,7),[('seam','W','Route8_Frlg'),('warp',0),('warp',3),('warp',1),('warp',0),'route7_route103_a','route103_cinnabar_a']),
 'coast':('PalletTown_Frlg',(12,18),[('seam','S','Route21_North_Frlg'),('seam','S','Route21_South_Frlg'),
     ('seam','S','CinnabarIsland_Frlg')]),
 # Mossdeep surfs north over the seam to Route 19, whose gatehouse (warp 0)
 # opens on Saffron's south door; Saffron's north door (warp 10) and its gate
 # room come out at Route 34's bottom gatehouse; Route 34's grass runs on into 115.
# Meteor Falls' east stair (warp 0) comes out of Blackthorn's old Ice Path
# mouth, and Blackthorn's south road runs straight onto Route 45, whose foot
# runs west onto Route 46's Dark Cave shelf.
 'north':('MossdeepCity',(28,17),[('seam','N','Route19_Frlg'),('warp',0),('warp',0),('warp',10),('warp',0),('seam','N','Route115'),('warp',0),('warp',0),('seam','S','Route45_hns'),('seam','W','Route46_hns'),('warp',2),('warp',0)]),
 'postgame':('LavenderTown_hns',(9,7),['lavender_harbor_a','harbor_frontier_a','harbor_frontier_b','lavender_harbor_b']),
}


def current(g):
    s=g.state()
    return next(n for n,i in IDS.items() if i==(s['group'],s['num']))


def water(behavior):
    return any(k in behavior for k in ['WATER','OCEAN','POND','SEAWEED']) and not any(k in behavior for k in ['BRIDGE','WATERFALL','SHALLOW'])


def pathfind(g,goal,avoid):
    s=g.state(); info=g.mapheader_info(); sx,sy=s['x'],s['y']
    start=(sx,sy,g.collision_at(sx,sy)[1]); previous={start:None}; queue=deque([start]); occupied=object_tiles(g)
    while queue:
        x,y,e=queue.popleft()
        if goal(x,y):
            result=[]; p=(x,y,e)
            while p is not None:
                result.append(p[:2]);p=previous[p]
            return result[::-1]
        for direction,(dx,dy) in DELTAS.items():
            xx,yy=x+dx,y+dy
            if not (0<=xx<info['w'] and 0<=yy<info['h']):continue
            c,ee=g.collision_at(xx,yy); b=BEHAVIORS[g.behavior_at(xx,yy)[0]]
            if b=='MB_JUMP_'+{'N':'NORTH','S':'SOUTH','E':'EAST','W':'WEST'}[direction]:
                xx+=dx;yy+=dy
                if not(0<=xx<info['w'] and 0<=yy<info['h']):continue
                c,ee=g.collision_at(xx,yy);b=BEHAVIORS[g.behavior_at(xx,yy)[0]]
            # A goal may itself be a trigger tile (a gated seam's edge).
            if c or (xx,yy) in occupied or ((xx,yy) in avoid and not goal(xx,yy)):continue
            if any(t in b for t in ['DOOR','WARP','LADDER','HOLE','SECRET_BASE','WATERFALL']):continue
            oldb=BEHAVIORS[g.behavior_at(x,y)[0]]
            if water(b) and not g.test_water:continue
            surf_edge=(water(b) and e in (0,1,3)) or (water(oldb) and ee in (0,1,3))
            if e not in (0,15) and ee not in (0,15) and e != ee and not surf_edge:continue
            node=(xx,yy,e if ee==15 else ee)
            if node not in previous:previous[node]=(x,y,e);queue.append(node)
    return None


def navigate(g,goal):
    name=current(g); d=MAPS[name]
    warps=[w for i,w in enumerate(d['warp_events']) if not (name=='IlexForest_hns' and i==1)]
    # A gate room's guard line (region_v7 GATE_ROOMS) falls through once its
    # requirement is met, so it never blocks a walk.
    avoid={(p['x'],p['y']) for p in d['coord_events']+warps if p.get('script') != 'Pox_StarterGate' and not p.get('script','').endswith('_Guard')}
    for _ in range(1500):
        s=g.state()
        assert current(g)==name,('unexpected transition',name,current(g))
        if goal(s['x'],s['y']):return
        path=pathfind(g,goal,avoid)
        assert path and len(path)>1,('no walking path',name,(s['x'],s['y']))
        for nxt in path[1:5]:
            s=g.state(); pos=(s['x'],s['y'])
            try:
                step_toward(g,pos,nxt)
            except AssertionError:
                assert g.u32(g.syms['gBattleTypeFlags']) == 0, 'unexpected battle during traversal'
                s=g.state()
                if (s['x'],s['y']) != pos:
                    break  # Native sideways stair animations can move diagonally.
                if water(BEHAVIORS[g.behavior_at(*nxt)[0]]):
                    print('Surf attempt',name,pos,nxt,flush=True)
                    g.tap(K.KEY_A,hold=2,wait=30)
                    for _ in range(300):
                        g.tap(K.KEY_A,hold=2,wait=12)
                        if g.u8(g.syms['sGlobalScriptContextStatus'])==2:break
                    g.frame(600)
                    s=g.state()
                    assert (s['x'],s['y']) != pos,('Surf did not start',name,pos,nxt)
                else:
                    # Some HNS side stairs only admit a particular approach.
                    # Replan around an edge that the real engine rejected.
                    avoid.add(nxt)
                break
            if current(g)!=name:return
    raise AssertionError(('walk timed out',name,g.state()))


def cross(g,direction,dest):
    for _ in range(8):
        g.tap(KEYS[direction],hold=24,wait=30)
        if current(g)==dest:
            g.frame(240)
            assert current(g)==dest
            return
    raise AssertionError(('crossing failed',dest,g.state()))


def setup(spawn=None):
    g=StoryGame(spawn=spawn);g.run('Pox_Squirtle')
    g.setvar(0x40F9,2)  # Completed fossil choice for topology-only walks.
    for tid in range(857,926):g.flag(0x4A0+tid-857,True)
    for tid in range(926,931):g.flag(0x4EB+tid-926,True)
    g.flag(0x4F9,True)
    # Johto trainers 932..937 (TRAINER_FLAG() in include/constants/flags.h), e.g.
    # Route 36's ALAN, whose sight would otherwise stop the central leg.
    for f in (0x082,0x4FA,0x4FF,0x91D,0x91E,0x91F):g.flag(f,True)
    g.write(g.syms['sWildEncountersDisabled'],1)
    # Touch the POX_EXT virtual flag block natively so its magic is set before
    # gate flags stored there (FLAG_POX_FRONTIER_INVITE) are written directly.
    table=g.syms['gScriptCmdTable']
    opof=lambda n:next(i for i in range((g.syms['gScriptCmdTableEnd']-table)//4) if g.u32(table+i*4)&~0x02000001==g.syms['ScrCmd_'+n]&~1)
    code=bytes([opof('setflag')])+struct.pack('<H',0xF7F)+bytes([opof('clearflag')])+struct.pack('<H',0xF7F)+bytes([2])
    for i,b in enumerate(code):g.write(g.syms['gStringVar4']+i,b)
    g.run(g.syms['gStringVar4'])
    for p in PORTS.values():
        for f in p['requires']:g.flag(f,True)
    for f in range(0x500,0x860):g.flag(f,True)
    g.flag('FLAG_POX_HIDE_UNUSED_ACTOR',True)
    # Story-mode Surf needs the SURF KEY (Lavender's gift, field_move.c), not
    # only badge 5; without it every water leg stalls at its first shoreline.
    surf_key=int(re.search(r"ITEM_SURF_KEY\s*=\s*(\d+)",(ROOT/'include/constants/items.h').read_text())[1])
    table=g.syms['gScriptCmdTable']
    op=next(i for i in range((g.syms['gScriptCmdTableEnd']-table)//4) if g.u32(table+i*4)&~0x02000001==g.syms['ScrCmd_additem']&~1)
    code=bytes([op])+struct.pack('<HH',surf_key,1)+bytes([2])
    for i,b in enumerate(code):g.write(g.syms['gStringVar4']+i,b)
    g.run(g.syms['gStringVar4'])
    g.flag('FLAG_BADGE07_GET',False);g.flag('FLAG_POX_STORY_SILPH',False)
    table=g.syms['gScriptCmdTable']
    op=next(i for i in range((g.syms['gScriptCmdTableEnd']-table)//4) if g.u32(table+i*4)&~0x02000001==g.syms['ScrCmd_setmonmove']&~1)
    code=b''.join(bytes([op,0,i])+struct.pack('<H',move) for i,move in enumerate([57,70,249,148]))+bytes([2])
    ptr=g.syms['gStringVar4']
    for i,b in enumerate(code):g.write(ptr+i,b)
    g.run(ptr)
    return g


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('leg',choices=LEGS);args=parser.parse_args()
    name,xy,steps=LEGS[args.leg];g=setup((name,*xy));g.test_water=args.leg not in ('early','central','route2')
    # The starter script leaves the player in Oak's lab; return to the leg's start.
    g.warp(name,*xy);g.frame(60)
    if args.leg == 'coast':
        g.flag('FLAG_POX_TRIGGERS_ENABLED',False);g.flag('FLAG_BADGE05_GET',True)
    if args.leg == 'central':
        # Topology after Route 36's story beats: the Sudowoodo is gone and the
        # sleeper has moved (both are object-hide flags, read on map load).
        g.flag('FLAG_POX_SUDOWOODO_CLEARED',True);g.flag('FLAG_POX_ROUTE36_SLEEPER_MOVED',True)
    out=ROOT/'plastic_ox/demo/shots/region_walk';out.mkdir(exist_ok=True)
    for index,step in enumerate(steps):
        print(index,current(g),g.state()['x'],g.state()['y'],'->',step,flush=True)
        try:
            if isinstance(step,str):
                p=PORTS[step];assert current(g)==p['source'];navigate(g,lambda x,y:(x,y)==tuple(p['approach']));cross(g,p['direction'],p['destination'])
            elif step[0]=='seam':
                _,direction,dest=step;info=g.mapheader_info();dx,dy=DELTAS[direction]
                source=current(g); sg,dg=GEOMETRY[source],GEOMETRY[dest]
                connection=next(c for c in MAPS[source]['connections'] if BYID[c['map']]==dest)
                offset=connection['offset']
                def open_seam(x,y):
                    if direction=='N': tx,ty=x-offset,dg.h-1
                    elif direction=='S': tx,ty=x-offset,0
                    elif direction=='W': tx,ty=dg.w-1,y-offset
                    else: tx,ty=0,y-offset
                    edge=(direction=='N' and y==0) or (direction=='S' and y==sg.h-1) or (direction=='W' and x==0) or (direction=='E' and x==sg.w-1)
                    return edge and sg.passable(x,y,g.test_water) and dg.passable(tx,ty,g.test_water)
                navigate(g,open_seam)
                cross(g,direction,dest)
            elif step[0]=='surfwarp':
                _,direction,dest,approach=step
                navigate(g,lambda x,y:(x,y)==approach)
                cross(g,direction,dest)
            else:
                w=MAPS[current(g)]['warp_events'][step[1]];dest=BYID[w['dest_map']]
                behavior=BEHAVIORS[g.behavior_at(w['x'],w['y'])[0]]
                if 'STAIR_WARP' in behavior:
                    dx=1 if 'LEFT' in behavior else -1
                    navigate(g,lambda x,y:(x,y)==(w['x']+dx,w['y']))
                elif '_ARROW_WARP' in behavior:
                    # An arrow warp fires on a press in its own direction:
                    # approach from behind so the crossing presses that way.
                    ax,ay=DELTAS[behavior.split('_')[1][0]]
                    navigate(g,lambda x,y:(x,y)==(w['x']-ax,w['y']-ay))
                else:
                    navigate(g,lambda x,y:abs(x-w['x'])+abs(y-w['y'])==1)
                s=g.state();direction=next(k for k,(dx,dy) in DELTAS.items() if (s['x']+dx,s['y']+dy)==(w['x'],w['y']))
                cross(g,direction,dest)
        finally:
            g.fb.to_pil().convert('RGB').save(out/f'{args.leg}_{index:02}.png')
    print('PASS continuous '+args.leg+' leg: '+str(len(steps))+' transitions, no intermediate setup warps',flush=True)


if __name__=='__main__':main()
