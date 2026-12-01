"""Physical v7 graph, applied last by build_story.py.

Text outputs are emitted through the story generator's apply_patch workflow.
Ports are selected from source geometry once and saved in region_ports.json;
subsequent regeneration uses those measured/reviewed coordinates verbatim.
"""
import copy
import json
import re
from pathlib import Path
from region_geometry import Geometry, DIRECTIONS

ROOT = Path(__file__).resolve().parents[2]
SPACE = ['FLAG_POX_STORY_SPACE_CENTER']
FUJI = ['FLAG_POX_STORY_FUJI']
MANSION = ['FLAG_POX_STORY_MANSION']
BADGES = [f'FLAG_BADGE{i:02}_GET' for i in range(1,9)]

# name: exploration anchor; the source component containing it owns the ports.
ANCHORS = {
    'PalletTown_Frlg':(13,10), 'Route101':(10,10), 'OldaleTown':(10,10),
    'Route29_hns':(60,20), 'CherrygroveCity_hns':(47,8), 'Route2_Frlg':(6,75),
    'IlexForest_hns':(22,62),
    'RustboroCity':(27,20), 'Route24_hns':(10,20), 'Route25_hns':(5,23),
    'Route44_hns':(1,15), 'MtMoon_Cave_hns':(10,11), 'Route33_hns':(27,18),
    'GoldenrodCity_hns':(28,37), 'Route35_hns':(15,47), 'NationalPark_Normal_hns':(39,24),
    'Route36_hns':(16,21), 'Route37_hns':(16,39), 'EcruteakCity_hns':(39,48),
    'Route119':(18,138), 'FortreeCity':(8,8), 'Route110':(15,95),
    'LavenderTown_hns':(9,7), 'Route8_Frlg':(60,20), 'Route7_hns':(5,12),
    'Route103':(10,10), 'Route21_North_Frlg':(12,10),
    'Route21_South_Frlg':(12,10), 'CinnabarIsland_Frlg':(12,10),
    'MossdeepCity':(28,17), 'Route127':(40,1),
    'Route19_Frlg':(12,8), 'SaffronCity_hns':(16,23), 'Route34_hns':(36,40),
    'Route115':(27,38), 'MeteorFalls_1F_1R':(6,38), 'BlackthornCity_hns':(27,49),
    'Route45_hns':(15,5), 'Route46_hns':(20,12), 'VictoryRoad_1F':(15,39),
    'IndigoPlateau_hns':(11,7), 'PlasticOx_Harbor':(11,13),
    'PlasticOx_Route20West':(50,12), 'PlasticOx_Route20East':(15,12),
    'BattleFrontier_OutsideWest':(26,66),
}
WATER = {'Route103','Route19_Frlg','Route21_North_Frlg','Route21_South_Frlg',
         'Route115','MossdeepCity','Route127','CinnabarIsland_Frlg',
         'PlasticOx_Route20West','PlasticOx_Route20East'}

# Only these authored portals have a reviewed outdoor throat wide enough to
# warrant adjacent coordinate triggers. Cave mouths, facilities, one-tile
# shortcuts, and gated/object-blocked mouths retain their canonical center
# trigger. The geometry/occupancy checks below still veto an individual lane.
LANE_PORTALS = {
    'rustboro_route44','route33_goldenrod','goldenrod_route35',
    'route119_fortree','route36_shortcut',
    'route110_lavender','lavender_route8',
    'route7_route103','oldale_route103','route103_cinnabar',
    'mossdeep_route127','route34_route115','blackthorn_route45','route46_route45',
    'lavender_harbor','harbor_frontier',
}

# Native Hoenn camera seams. The trail keeps its story gate as a set of
# coordinate triggers along the shared edge, but an open gate never warps:
# the player simply walks across the map connection in either direction.
# key: (connection from a, connection from b, offset)
SEAM_TRAILS = {
    # Rustboro's east road (rows 8..12) meets Route 44's west path (14..16):
    # city row 10 = route row 15. Both edges are tree/cliff walls elsewhere.
    'rustboro_route44': ('right', 'left', -5),
    'route119_fortree': ('right', 'left', 0),
    # Route 110's three exits; route110_seams.py cuts the matching geometry.
    'fortree_route110': ('right', 'left', 5),
    'route36_shortcut': ('right', 'left', -49),
    'route110_lavender': ('down', 'up', 3),
    # Lavender's west road and Route 8's east meadow share three rows
    # (Lavender 9..11 = Route 8 19..21); both use the HNS Kanto tilesets.
    'lavender_route8': ('left', 'right', -10),
    # Route 34's north path (x 25..28) runs on as tall grass into Route 115's
    # south strip (x 19..22); mossdeep_north_road.py lays the grass.
    'route34_route115': ('up', 'down', 6),
    # Blackthorn's south road runs straight onto Route 45 (HNS native join).
    'blackthorn_route45': ('down', 'up', -6),
    # Route 46's top shelf (rows 10..13) runs east onto Route 45's foot
    # (rows 85..88): the native HNS join. The gate stands on Route 46's edge,
    # so the Dark Cave shelf cannot climb into Route 45 early; Route 45's
    # ledges still stop anyone below row 35 from reaching Blackthorn.
    'route46_route45': ('right', 'left', -75),
}

# Seam and edge ports pinned to the map edge. Geometry.port() otherwise picks
# the nearest interior tile, which turns a road edge into a mid-map portal.
PINNED_PORTS = {
    'lavender_route8_a': {'tile': [0, 10], 'approach': [1, 10], 'direction': 'W'},
    'lavender_route8_b': {'tile': [67, 20], 'approach': [66, 20], 'direction': 'E'},
    'route7_route103_a': {'tile': [0, 6], 'approach': [1, 6], 'direction': 'W'},
    # Route 103's sand road leaves the east edge on rows 9..10; the lanes
    # (9..11) follow it, and src/plastic_ox_borders.c draws it past the edge.
    'route7_route103_b': {'tile': [79, 10], 'approach': [78, 10], 'direction': 'E'},
    'route34_route115_a': {'tile': [27, 0], 'approach': [27, 1], 'direction': 'N'},
    # Blackthorn's south road (x 20..23) runs onto Route 45's sand (x 26..29).
    'blackthorn_route45_a': {'tile': [21, 59], 'approach': [21, 58], 'direction': 'S'},
    'route46_route45_a': {'tile': [26, 12], 'approach': [25, 12], 'direction': 'E'},
}

# Saffron's gatehouses. East and west, as in FRLG: an arrow doorway on each
# outdoor map leads into the FRLG gate room, whose guard holds the counter
# line until the requirement is met. North and south use the HNS gate rooms
# behind Saffron's own gatehouse doors: the south room opens onto the
# gatehouse at the top of Route 19 (mossdeep_north_road.py), the north room
# onto Route 34's old Ilex gatehouse at the bottom of that route.
# key, outdoor A, A door tile(s), room, room warps to A, outdoor B, B door
# tile(s), room warps to B, requirement, step back for a player refused from A.
GATE_ROOMS = [
    ('route8_saffron', 'Route8_Frlg', (3, 21), 'Route8_WestEntrance_Frlg', (2, 3),
     'SaffronCity_hns', (62, 27), (0, 1), SPACE, 'walk_right'),
    ('route7_saffron', 'Route7_hns', (15, 12), 'Route7_EastEntrance_Frlg', (0, 1),
     'SaffronCity_hns', (2, 27), (2, 3), SPACE, 'walk_left'),
    ('route19_saffron', 'Route19_Frlg', [(11, 5), (12, 5)], 'Gate_SaffronCity_Route6_hns', (1,),
     'SaffronCity_hns', [(28, 46), (29, 46)], (0,), SPACE, 'walk_down'),
    ('saffron_route34', 'SaffronCity_hns', [(28, 5), (29, 5)], 'Gate_SaffronCity_Route5_hns', (1,),
     'Route34_hns', [(30, 67), (31, 67), (32, 67), (33, 67)], (0,), SPACE + ['FLAG_POX_HIDE_SILPH_GIOVANNI'], 'walk_down'),
]
# HNS gate rooms come with no warps: a door at the top (warp 0, north side) and
# the bottom (warp 1, south side). Their guard stands behind the west counter;
# the trigger line spans the hall between the doors.
HNS_GATE_ROOMS = {'Gate_SaffronCity_Route6_hns', 'Gate_SaffronCity_Route5_hns'}
GATE_TEXT = {
    'route8_saffron': (
        'Sorry, SAFFRON CITY is closed.\\nNobody goes in until we hear otherwise.$',
        'The city asked us to keep this road\\nshut. Don\'t ask me why, either.\\p'
        'Heading west? The UNDERGROUND PATH\\nruns right under the city.$',
        'SAFFRON\'s open again. Go on\\nthrough, it\'s been a long wait.$'),
    'route7_saffron': (
        'Hold it. SAFFRON CITY is closed\\nfrom this side as well.$',
        'Orders came down this morning.\\nSame as yesterday. Same as the day\\lbefore that.$',
        'The gate\'s open now. Mind the\\ncrowds on the other side.$'),
    'route19_saffron': (
        'Stop there. SAFFRON CITY is sealed\\nuntil the city lifts the order.$',
        'Folks from MOSSDEEP keep rowing up\\nhere hoping I\'ll bend. I won\'t.\\p'
        'Word is the SPACE CENTER has the\\ncity\'s ear. Try asking over there.$',
        'SAFFRON\'s gates are open. Straight\\nup and you\'re in the city.$'),
    # A SILPH scientist holds the north road while TEAM ROCKET holds the tower.
    'saffron_route34': (
        'Please, not this way! TEAM ROCKET\\nhas men watching the north road.\\p'
        'Nobody leaves until SILPH CO.\\nis back in our hands.$',
        'I got out of SILPH through the\\nloading dock. The ROCKETS took\\l'
        'every floor above the lobby.\\p'
        'Their boss is up in the boardroom.\\nUntil he\'s gone, I\'m keeping\\l'
        'people off this road.$',
        'The ROCKETS cleared out of SILPH!\\nThe north road to ROUTE 34 is\\l'
        'safe again. Thank you!$'),
}

# These transitions are visually self-explanatory roads.  Extra object signs
# narrowed their approaches and duplicated nearby native wayfinding.
SIGNLESS_TRAILS = {'rustboro_route44'}
# Single endpoints whose approach is an open road edge; a sign would stand in a lane.
SIGNLESS_ENDPOINTS = {'route7_route103_a', 'route7_route103_b'}
# Trails with no reverse portal. Route 103 drops south to Cinnabar; nothing on
# the island leads back (map bible, Stage 7).
ONE_WAY_TRAILS = {'route103_cinnabar'}

# Explicit source/destination port targets. A target may name a compass edge;
# coordinates denote a native gate plaza, cave mouth, or dock.
TRAILS = [
    ('rustboro_route44','RustboroCity',(39,10),'Route44_hns',(0,15),['FLAG_BADGE01_GET']),
    ('route33_goldenrod','Route33_hns','W','GoldenrodCity_hns','S',[]),
    ('goldenrod_route35','GoldenrodCity_hns',(33,8),'Route35_hns','S',[]),
    ('route119_fortree','Route119',(39,8),'FortreeCity','W',['FLAG_POX_STORY_WEATHER']),
    ('fortree_route110','FortreeCity','E','Route110',(0,3),['FLAG_BADGE04_GET']),
    ('route36_shortcut','Route36_hns','E','Route110',(0,69),['FLAG_POX_REACHED_FORTREE']),
    ('route110_lavender','Route110','S','LavenderTown_hns','N',['FLAG_BADGE04_GET']),
    ('lavender_route8','LavenderTown_hns','W','Route8_Frlg','E',FUJI),
    ('route7_route103','Route7_hns','W','Route103','E',FUJI),
    ('oldale_route103','OldaleTown','N','Route103',(10,20),FUJI),
    ('route103_cinnabar','Route103',(10,15),'CinnabarIsland_Frlg',(12,12),FUJI),
    # Cinnabar -> Route 20 West and Route 20 East -> Mossdeep are open sea
    # connections, not portals: south_isles.py (SEAMS) owns them.
    # Open sea south of Mossdeep: the three Regi caves, each sealed by its tablet.
    ('mossdeep_route127','MossdeepCity','S','Route127','N',[]),
    # Mossdeep -> Route 19 is an open sea connection (south_isles.py SEAMS);
    # Route 19 -> Saffron -> Route 34 are gatehouses (GATE_ROOMS). Route 34
    # replaced the empty Route 5 as Saffron's north road to Meteor Falls.
    ('route34_route115','Route34_hns','N','Route115','S',SPACE),
    # Meteor Falls' east stair and Blackthorn's old Ice Path mouth are a plain
    # warp pair (blackthorn.py); the north is already behind the Saffron gates.
    ('blackthorn_route45','BlackthornCity_hns','S','Route45_hns','N',SPACE),
    ('route46_route45','Route46_hns','E','Route45_hns','W',SPACE),
    ('ecruteak_league','EcruteakCity_hns','W','VictoryRoad_1F',(15,39),BADGES),
    ('victory_indigo','VictoryRoad_1F',(39,6),'IndigoPlateau_hns','S',BADGES),
    # Postgame: OAK's FRONTIER INVITE (frontier.py), not the Hall of Fame alone.
    ('lavender_harbor','LavenderTown_hns','S','PlasticOx_Harbor',(11,13),['FLAG_POX_FRONTIER_INVITE']),
    ('harbor_frontier','PlasticOx_Harbor',(19,14),'BattleFrontier_OutsideWest',(26,66),['FLAG_POX_FRONTIER_INVITE']),
]


def sign_origin(name):
    """Second sign line naming the map the sign stands on, so two trails to
    the same destination never share identical sign text."""
    base=re.sub(r'_(hns|Frlg)$','',name)
    base=re.sub(r'(?<=[a-z])(?=[A-Z0-9])',' ',base).replace('_',' ')
    return 'You are leaving '+base.upper()[:22]


def apply_region(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))
    def save(name, data):
        indent=4 if name in {'DarkCave_SouthSide_hns','Gate_AzaleaTown_IlexForest_hns','Route116'} else 2
        put(f'data/maps/{name}/map.json',json.dumps(data,indent=indent)+'\n')
    def mid(name):
        return load(name)['id']

    # Preserve groups/room IDs; the harbor uses a native, recognizable terminal.
    if not read('data/maps/PlasticOx_Harbor/map.json'):
        harbor=copy.deepcopy(load('SlateportCity_Harbor'))
        harbor.update(id='MAP_PLASTIC_OX_HARBOR',name='PlasticOx_Harbor',connections=[],warp_events=[],coord_events=[],bg_events=[],object_events=[])
        save('PlasticOx_Harbor',harbor)
    groups=json.loads(read('data/maps/map_groups.json'))
    if 'PlasticOx_Harbor' not in groups['gMapGroup_PlasticOxV7']:
        groups['gMapGroup_PlasticOxV7'].append('PlasticOx_Harbor')
    put('data/maps/map_groups.json',json.dumps(groups,indent=2)+'\n')

    # Remove only obsolete outdoor connections; keep the proven opening seams
    # and native north/south joins that agree with v7.
    keep = {
        'PalletTown_Frlg':{'MAP_ROUTE101','MAP_ROUTE21_NORTH'},
        'Route21_North_Frlg':{'MAP_ROUTE21_SOUTH','MAP_PALLET_TOWN'},
        'Route21_South_Frlg':{'MAP_ROUTE21_NORTH','MAP_CINNABAR_ISLAND'},
        'CinnabarIsland_Frlg':{'MAP_ROUTE21_SOUTH'},
        'Route101':{'MAP_PALLET_TOWN','MAP_OLDALE_TOWN'},
        'OldaleTown':{'MAP_ROUTE101','MAP_ROUTE29_HNS'},
        'Route29_hns':{'MAP_OLDALE_TOWN','MAP_CHERRYGROVE_CITY_HNS'},
        'CherrygroveCity_hns':{'MAP_ROUTE29_HNS','MAP_ROUTE2'},
        'Route2_Frlg':{'MAP_CHERRYGROVE_CITY_HNS','MAP_RUSTBORO_CITY'},
        'RustboroCity':{'MAP_ROUTE2','MAP_ROUTE24_HNS'},
        'Route24_hns':{'MAP_RUSTBORO_CITY','MAP_ROUTE25_HNS','MAP_CERULEAN_CITY'},
        'Route25_hns':{'MAP_ROUTE24_HNS'},
        'Route35_hns':{'MAP_ROUTE36_HNS'},
        'Route36_hns':{'MAP_ROUTE37_HNS','MAP_ROUTE35_HNS'}, 'Route37_hns':{'MAP_ROUTE36_HNS','MAP_ECRUTEAK_CITY_HNS'},
        'EcruteakCity_hns':{'MAP_ROUTE37_HNS'},
        'BattleFrontier_OutsideWest':{'MAP_BATTLE_FRONTIER_OUTSIDE_EAST'},
    }
    retired={'Route2_hns','Route3_hns','Route4_hns','Route14_hns','Route16_hns','Route26_hns','Route5_hns','Route38_hns','Route41_hns','Route6_hns'}
    retired.update({'Route1_Frlg','Route31_hns','Route104','Gate_AzaleaTown_IlexForest_hns','CinnabarIsland_hns'})
    active=set(ANCHORS)
    extra_frlg=['UndergroundPath_EastEntrance_Frlg','UndergroundPath_WestEntrance_Frlg','UndergroundPath_EastWestTunnel_Frlg']+[f'SeafoamIslands_{floor}_Frlg' for floor in ['1F','B1F','B2F','B3F','B4F']]
    story_frlg=['PokemonMansion_1F_Frlg','MtMoon_1F_Frlg','MtMoon_B1F_Frlg','MtMoon_B2F_Frlg']
    route2_rooms=['Route2_ViridianForest_NorthEntrance_Frlg','Route2_ViridianForest_SouthEntrance_Frlg','Route2_House_Frlg','Route2_EastBuilding_Frlg']
    extra_frlg += route2_rooms
    for name in extra_frlg:
        d=load(name);d['region']='REGION_HOENN'
        d['object_events']=[o for o in d.get('object_events',[]) if not o.get('script','').startswith('PoxRegion_')]
        d['bg_events']=[o for o in d.get('bg_events',[]) if not o.get('script','').startswith('PoxRegion_')]
        save(name,d)
    layouts=json.loads(read('data/layouts/layouts.json'))
    for name in ['MtMoon_1F_Frlg','MtMoon_B1F_Frlg','MtMoon_B2F_Frlg']:
        d=load(name);d['region']='REGION_HOENN'
        save(name,d)
    needed={load(n)['layout'] for n in active | set(extra_frlg) | set(story_frlg)}
    needed.update(['LAYOUT_SEAFOAM_ISLANDS_B3F_CURRENT_STOPPED','LAYOUT_SEAFOAM_ISLANDS_B4F_CURRENT_STOPPED'])
    for layout in layouts['layouts']:
        if layout['id'] in needed and layout.get('layout_version')=='frlg':
            layout['include_in_versions']=sorted(set(layout.get('include_in_versions',[])) | {'emerald'})
    put('data/layouts/layouts.json',json.dumps(layouts,indent=2)+'\n')
    for name in sorted(active | retired):
        raw=read(f'data/maps/{name}/map.json')
        if not raw:
            continue
        d=json.loads(raw)
        d['connections']=[c for c in d.get('connections') or [] if c['map'] in keep.get(name,set())]
        if name in retired:
            d['warp_events']=[]
            d['coord_events']=[]
            for field in ['object_events','bg_events']:
                d[field]=[o for o in d.get(field,[]) if not o.get('script','').startswith('PoxRegion_')]
            script_path=f'data/maps/{name}/scripts.inc'
            old=read(script_path)
            put(script_path,re.sub(r'\A.*?\t.byte 0',name+'_MapScripts::\n\t.byte 0',old,count=1,flags=re.S))
        if name in active:
            d['region']='REGION_HOENN'
            d['object_events']=[o for o in d.get('object_events',[]) if not o.get('script','').startswith('PoxRegion_') or not o.get('script','').endswith('_Sign')]
            d['bg_events']=[o for o in d.get('bg_events',[]) if not o.get('script','').startswith('PoxRegion_') or not o.get('script','').endswith('_Sign')]
            # Remove source-world quest triggers; authored Pallet starter gate survives.
            d['coord_events']=[c for c in d.get('coord_events',[]) if c.get('script')=='Pox_StarterGate']
            if name == 'IlexForest_hns':
                # Imported HNS NPC sprites reset Emerald as they enter the
                # camera; retain the NPCs with equivalent native graphics.
                native_gfx = {
                    'OBJ_EVENT_GFX_PICNICKER_HNS':'OBJ_EVENT_GFX_PICNICKER',
                    'OBJ_EVENT_GFX_FAT_MAN_HNS':'OBJ_EVENT_GFX_FAT_MAN',
                    'OBJ_EVENT_GFX_BUG_CATCHER_HNS':'OBJ_EVENT_GFX_BUG_CATCHER',
                    'OBJ_EVENT_GFX_KIMONO_HNS':'OBJ_EVENT_GFX_WOMAN_3',
                }
                for o in d.get('object_events',[]):
                    o['graphics_id']=native_gfx.get(o.get('graphics_id'),o.get('graphics_id'))
            for o in d.get('object_events',[]):
                if name.endswith('_hns') and o.get('trainer_type')=='TRAINER_TYPE_NORMAL':
                    local_script=read(f'data/maps/{name}/scripts.inc')
                    label=o['script']
                    if label+'::' in local_script and not re.search(re.escape(label)+r'::\s*trainerbattle',local_script):
                        # Earlier imports retained trainer sight metadata on
                        # dialogue-only placeholder scripts. Sight detection
                        # treats their text as trainer data and crashes.
                        o['trainer_type']='TRAINER_TYPE_NONE'
                if 'WANDER' in o.get('movement_type',''):
                    o['movement_type']='MOVEMENT_TYPE_FACE_DOWN'
                # COZMO stays: Meteor Falls 1F gives him Plastic Ox lines (2026-11-30).
                if o.get('script')=='0x0' or any(x in o.get('script','') for x in ['Wally','Kecleon','BridgeAqua']):
                    o['flag']='FLAG_POX_HIDE_UNUSED_ACTOR'
                # Route 119's invisible KECLEON stay, revealed with the DEVON
                # SCOPE that LINDEN hands over after Winona (as in Emerald).
                m=re.fullmatch(r'Route119_EventScript_Kecleon(\d)',o.get('script',''))
                if name=='Route119' and m:
                    o['flag']='FLAG_HIDE_ROUTE_119_KECLEON_'+m[1]
            if name in ['Route33_hns','Route44_hns','Route45_hns']:
                geometry=Geometry(name,d)
                d['object_events']=[o for o in d['object_events'] if 0<=o['x']<geometry.w and 0<=o['y']<geometry.h]
        save(name,d)

    # Restore stable camera connections, including Cherrygrove's Route 2 trail
    # and the native FRLG coastal chain south of Route 21. Pallet's edge is
    # intentionally handled by water-tile triggers: a native connection accepts
    # walking across every overlapping tile and therefore cannot enforce Surf.
    coastal_connections = {
        'CherrygroveCity_hns': [
            {'map':'MAP_ROUTE29_HNS','offset':-6,'direction':'right'},
            {'map':'MAP_ROUTE2','offset':25,'direction':'up'},
        ],
        'Route2_Frlg': [
            {'map':'MAP_RUSTBORO_CITY','offset':-6,'direction':'up'},
            {'map':'MAP_CHERRYGROVE_CITY_HNS','offset':-25,'direction':'down'},
        ],
        'RustboroCity': [
            {'map':'MAP_ROUTE2','offset':6,'direction':'down'},
            {'map':'MAP_ROUTE24_HNS','offset':3,'direction':'up'},
        ],
        'Route24_hns': [
            {'map':'MAP_ROUTE25_HNS','offset':0,'direction':'up'},
            {'map':'MAP_RUSTBORO_CITY','offset':-3,'direction':'down'},
            # The river surfs south into Cerulean City's north pond and its
            # natural Cerulean Cave mouth; the engine prefers the open side
            # where the two south connections overlap (src/fieldmap.c).
            {'map':'MAP_CERULEAN_CITY','offset':-8,'direction':'down'},
        ],
        'Route25_hns': [
            {'map':'MAP_ROUTE24_HNS','offset':0,'direction':'down'},
        ],
        'PalletTown_Frlg': [
            {'map':'MAP_ROUTE101','offset':2,'direction':'up'},
        ],
        'Route21_North_Frlg': [
            {'map':'MAP_ROUTE21_SOUTH','offset':0,'direction':'down'},
        ],
        'Route21_South_Frlg': [
            {'map':'MAP_ROUTE21_NORTH','offset':0,'direction':'up'},
            {'map':'MAP_CINNABAR_ISLAND','offset':0,'direction':'down'},
        ],
        'CinnabarIsland_Frlg': [
            {'map':'MAP_ROUTE21_SOUTH','offset':0,'direction':'up'},
        ],
    }
    for name, connections in coastal_connections.items():
        d=load(name);d['connections']=connections;save(name,d)
    for key,(a_dir,b_dir,offset) in SEAM_TRAILS.items():
        _,a,_,b,_,_=next(t for t in TRAILS if t[0]==key)
        for name,other,direction,off in [(a,b,a_dir,offset),(b,a,b_dir,-offset)]:
            d=load(name)
            d['connections']=[c for c in d['connections'] if c['map']!=mid(other)]
            d['connections'].append(dict(map=mid(other),offset=off,direction=direction))
            save(name,d)
    # Wayfinding belongs beside the four-lane entrance, not on the bridge.
    d=load('RustboroCity')
    d['bg_events']=[b for b in d.get('bg_events',[]) if b.get('script') != 'RustboroCity_EventScript_TunnelSign']
    d['object_events']=[o for o in d['object_events'] if o.get('script') != 'PoxRustboroNorthSign']
    d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_SIGN',x=23,y=6,elevation=3,
        movement_type='MOVEMENT_TYPE_NONE',movement_range_x=0,movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
        script='PoxRustboroNorthSign',flag='0'))
    save('RustboroCity',d)
    d=load('Route44_hns')
    d['bg_events']=[b for b in d.get('bg_events',[])
                    if (b.get('x'),b.get('y')) not in {(5,17),(66,13)}]
    save('Route44_hns',d)
    # Continuous Surf passage: both maps share the water opening at x=7..10.
    for name, dest, direction, obsolete_script in [
        ('PalletTown_Frlg', 'MAP_ROUTE21_NORTH', 'down', 'PalletTown_SurfToRoute21'),
        ('Route21_North_Frlg', 'MAP_PALLET_TOWN', 'up', 'Route21_North_SurfToPallet'),
    ]:
        d=load(name)
        d['connections']=[c for c in d['connections'] if c['map'] != dest]
        d['connections'].append(dict(map=dest, offset=0, direction=direction))
        d['coord_events']=[e for e in d['coord_events'] if e['script'] != obsolete_script]
        save(name,d)

    # Explicit warp closures prevent original-world doors/caves from becoming
    # alternate routes. Preserve local homes, shops, and intentional dungeons.
    remove_dest={
        'Route104':{'MAP_PETALBURG_WOODS','MAP_ROUTE104_MR_BRINEYS_HOUSE'},
        'RustboroCity':{'MAP_RUSTBORO_CITY'}, 'GoldenrodCity_hns':{'MAP_ROUTE4_HNS'},
        'MtMoon_Cave_hns':{'MAP_ROUTE3_HNS','MAP_ROUTE4_HNS'},
        'Route103':{'MAP_ALTERING_CAVE'},
        'Route115':{'MAP_TERRA_CAVE_ENTRANCE'},
        'MeteorFalls_1F_1R':{'MAP_ROUTE114'},
        'VictoryRoad_1F':{'MAP_EVER_GRANDE_CITY'},
    }
    # Keep warp indices of retained floors/interiors stable; an obsolete
    # external warp is retargeted to a local landing instead of compacting IDs.
    for name, destinations in remove_dest.items():
        d=load(name)
        for w in d['warp_events']:
            if w['dest_map'] in destinations:
                w['dest_map']=mid(name)
                w['dest_warp_id']=str(d['warp_events'].index(w))
        # Regional mouths are replaced with explicit trail triggers below.
        if name in ('RustboroCity','GoldenrodCity_hns','MtMoon_Cave_hns','Route103'):
            d['warp_events']=[w for w in d['warp_events'] if w['dest_map'] != mid(name)]
        save(name,d)

    # Local Cottage entry and return; no Fortree service remains.
    d=load('Route25_BillsHouse_hns')
    d['object_events']=[o for o in d['object_events'] if o['script']!='Pox_CottageExit']
    d['warp_events']=[dict(x=7,y=9,elevation=0,dest_map=mid('Route25_hns'),dest_warp_id='0')]
    save('Route25_BillsHouse_hns',d)

    # The native east-west Underground is independent of Saffron's surface gates.
    d=load('Route8_Frlg')
    d['warp_events']=[d['warp_events'][0]]
    # The hut's door (route8_tunnel_hut.py), not a lane cut through the hut.
    d['warp_events'][0].update(x=12,y=18,dest_warp_id='1')
    save('Route8_Frlg',d)
    d=load('Route7_hns')
    # The tunnel hut's own door (7,16) is warp 0; GATE_ROOMS appends the
    # Saffron gatehouse arrow as warp 1.
    d['warp_events']=[dict(x=7,y=16,elevation=3,dest_map=mid('UndergroundPath_WestEntrance_Frlg'),dest_warp_id='0')]
    # The donor's second sign event sat on the hut door itself.
    d['bg_events']=[b for b in d.get('bg_events',[]) if (b['x'],b['y'])!=(7,16)]
    # Route 7 keeps the donor's open grass patch: no added Cut tree or fence.
    d['object_events']=[o for o in d.get('object_events',[]) if o.get('script')!='EventScript_CutTree']
    save('Route7_hns',d)
    d=load('UndergroundPath_WestEntrance_Frlg')
    for w in d['warp_events'][:3]:
        w.update(dest_map=mid('Route7_hns'),dest_warp_id='0')
    save('UndergroundPath_WestEntrance_Frlg',d)
    for name in ['UndergroundPath_EastEntrance_Frlg','UndergroundPath_WestEntrance_Frlg','UndergroundPath_EastWestTunnel_Frlg']:
        d=load(name);d['region']='REGION_HOENN';d['coord_events']=[]
        save(name,d)

    # Seafoam's doors lead back onto the FRLG ROUTE 20; the route's own rocks
    # keep its two sides apart (south_isles.SEAMS). The CINNABAR-side door
    # (72,14) opens on 1F's WEST entrance: FireRed's boulder puzzle starts
    # there, and the east entrance only leads to B3F's current, which is
    # passable after the boulders stop it. So the far door (60,8) is the
    # east entrance, the cave's exit.
    sea=load('SeafoamIslands_1F_Frlg')
    sea['warp_events'][3].update(dest_map=mid('Route20_Frlg'),dest_warp_id='1')
    sea['warp_events'][4].update(dest_map=mid('Route20_Frlg'),dest_warp_id='0')
    save('SeafoamIslands_1F_Frlg',sea)
    r20=load('Route20_Frlg')
    for w in r20['warp_events']:
        if w['dest_map']==mid('SeafoamIslands_1F_Frlg'):
            w['dest_warp_id']={(72,14):'3',(60,8):'4'}[(w['x'],w['y'])]
    save('Route20_Frlg',r20)

    # Select ports once. Pinning coordinates keeps actor/flag edits from moving roads.
    path='plastic_ox/alpha/region_ports.json'
    ports=json.loads(read(path)) if read(path) else {}
    ports={k:v for k,v in ports.items() if not k.startswith(('cherry_route1','route1_route31','ilex_route104',
                                                             'lavender_route8','route8_saffron','route7_saffron','route2_rustboro',
                                                             'route24_route25','route35_park','park_route36','ecruteak_route119',
                                                             'underground_west','route45_route46'))}
    # Route 46 meets Route 45 at their native seam (route46_route45); the old
    # one-way portal in Route 45's south-west pocket is retired.
    d=load('Route45_hns')
    d['coord_events']=[c for c in d['coord_events'] if not c.get('script','').startswith('PoxRegion_route45_route46_a')]
    for field in ('object_events','bg_events'):
        d[field]=[o for o in d[field] if not o.get('script','').startswith('PoxRegion_route45_route46_a')]
    save('Route45_hns',d)
    ports.update(copy.deepcopy(PINNED_PORTS))
    reserved={}
    for key,a,at,b,bt,requirements in TRAILS:
        for suffix,name in [('_a',a),('_b',b)]:
            if key+suffix in ports:
                p=ports[key+suffix]
                reserved.setdefault(name,[]).extend([tuple(p['tile']),tuple(p['approach'])])
    records=[]
    scripts=['PoxRegion_TrailHint::\n\tmsgbox PoxRegion_TrailText, MSGBOX_SIGN\n\tend',
             'PoxRegion_TrailText::\n\t.string "Follow the marked trails to the\\nnext town.$"',
             'PoxRegion_ClosedText::\n\t.string "This passage is still closed.\\nReturn after your next objective.$"']
    scripts.append('PoxRustboroNorthSign::\n\tmsgbox PoxRustboroNorthSign_Text, MSGBOX_SIGN\n\tend\nPoxRustboroNorthSign_Text::\n\t.string "ROUTE 24 - NORTH\\nBILL\'S COTTAGE via ROUTE 25$"')
    sign_text = {
        'route7_route103_b': 'ROUTE 7\\nKeep to the marked passage.$',
        'route103_cinnabar_a': 'CINNABAR ISLAND\\nFollow the passage south.$',
    }
    # Route 34 is Saffron's north road now, so its old Act I door off
    # Route 116 (an up-connection with no return and a dangling warp) is shut.
    d=load('Route116')
    d['connections']=[c for c in d.get('connections') or [] if c['map']!='MAP_ROUTE34_HNS']
    d['warp_events']=[w for w in d['warp_events'] if w['dest_map']!='MAP_ROUTE34_HNS']
    save('Route116',d)
    # FRLG trainer IDs aren't part of Emerald's trainer table. Keep these
    # people and their authored dialogue without invoking unrelated trainers.
    for name in ['Route8_Frlg','Route19_Frlg','Route21_North_Frlg','Route21_South_Frlg']:
        d=load(name)
        dialogue_sources=read(f'data/maps/{name}/scripts.inc')
        if name.startswith('Route21_'):
            dialogue_sources+='\n'+read('data/maps/Route21_North_Frlg/scripts.inc')+'\n'+read('data/maps/Route21_South_Frlg/scripts.inc')
        for obj in d['object_events']:
            if '_EventScript_' in obj.get('script',''):
                label=obj['script']
                dialogue=label.replace('_EventScript_','_Text_')+'PostBattle'
                if dialogue+'::' in dialogue_sources:
                    obj['trainer_type']='TRAINER_TYPE_NONE'
                    scripts.append(f'{label}::\n\tmsgbox {dialogue}, MSGBOX_NPC\n\tend')
        save(name,d)
    for floor,item,label in [('1F','ICE_HEAL','IceHeal'),('B1F','WATER_STONE','WaterStone'),('B1F','REVIVE','Revive'),('B2F','BIG_PEARL','BigPearl'),('B4F','ULTRA_BALL','UltraBall')]:
        scripts.append(f'SeafoamIslands_{floor}_EventScript_Item{label}::\n\tfinditem ITEM_{item}\n\tend')
    scripts.append('PoxRegion_RemoveStaticMon::\n\tremoveobject VAR_LAST_TALKED\n\trelease\n\tend\nPoxRegion_MonFlewAway::\n\tremoveobject VAR_LAST_TALKED\n\tmsgbox PoxRegion_MonFlewAwayText, MSGBOX_DEFAULT\n\trelease\n\tend\nPoxRegion_MonFlewAwayText::\n\t.string "The POKéMON flew away!$"')

    # FRLG's hidden-item constants are zero-valued compatibility shims in
    # Emerald. Give these ten retained pickups unique real alpha item flags.
    item_number=46
    header=read('include/constants/plastic_ox_flags.h')
    for name in ['Route8_Frlg','UndergroundPath_EastWestTunnel_Frlg','SeafoamIslands_B3F_Frlg','SeafoamIslands_B4F_Frlg']:
        d=load(name)
        for item in d.get('bg_events',[]):
            if item.get('type')!='hidden_item':
                continue
            flag=f'FLAG_POX_HIDDEN_V7_{item_number}'
            item['flag']=flag
            if f'#define {flag} ' not in header:
                header=header.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H',f'#define {flag} (POX_HIDDEN_ITEMS_BASE + {item_number})\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
            item_number+=1
        save(name,d)
    d=load('Route21_North_Frlg')
    # Pallet is an HNS layout, so Route 21 draws its margin from its own edge;
    # FRLG's clone of Pallet's fat man would stand on that painted water.
    d['object_events']=[o for o in d['object_events']
                        if not (o.get('type')=='clone' and o.get('target_map')=='MAP_PALLET_TOWN')]
    for item in d.get('bg_events',[]):
        if item.get('type')=='hidden_item':
            item['flag']='FLAG_POX_HIDDEN_V7_60'
    save('Route21_North_Frlg',d)
    if '#define FLAG_POX_HIDDEN_V7_60 ' not in header:
        header=header.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H','#define FLAG_POX_HIDDEN_V7_60 0x493\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
    # Native FRLG flag/var aliases are zero in Emerald. Reserve independent
    # persistent state for the retained boulder puzzle, pickups and Articuno.
    native_flags=['FLAG_STOPPED_SEAFOAM_B3F_CURRENT','FLAG_STOPPED_SEAFOAM_B4F_CURRENT']
    native_flags += [f'FLAG_HIDE_SEAFOAM_{floor}_BOULDER_{i}' for floor,count in [('1F',2),('B1F',2),('B2F',2),('B3F',6),('B4F',2)] for i in range(1,count+1)]
    native_flags += ['FLAG_FOUGHT_ARTICUNO','FLAG_HIDE_ARTICUNO']
    native_flags += [f'FLAG_HIDE_SEAFOAM_ISLANDS_{item}' for item in ['1F_ICE_HEAL','B1F_REVIVE','B1F_WATER_STONE','B2F_BIG_PEARL','B4F_ULTRA_BALL']]
    allocations=list(range(0x03C,0x050))+[0x0E9,0x1AA,0x27E]
    replacements={flag:flag.replace('FLAG_','FLAG_POX_',1) for flag in native_flags}
    for flag,value in zip(native_flags,allocations,strict=True):
        new=replacements[flag]
        if f'#define {new} ' not in header:
            header=header.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H',f'#define {new} 0x{value:03X}\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
    replacements['VAR_MAP_SCENE_SEAFOAM_ISLANDS_B4F']='VAR_POX_SEAFOAM_STATE'
    replacements.update(EventScript_RemoveStaticMon='PoxRegion_RemoveStaticMon',EventScript_MonFlewAway='PoxRegion_MonFlewAway')
    def remap(text):
        return re.sub(r'\b(?:'+ '|'.join(replacements)+r')\b',lambda m:replacements[m[0]],text)
    for name in extra_frlg+['Route20_Frlg']:
        for filename in ['map.json','scripts.inc']:
            native_path=f'data/maps/{name}/{filename}'
            put(native_path,remap(read(native_path)))
    put('include/constants/plastic_ox_flags.h',header)

    def port(key,name,target,anchor=None):
        if key in ports:
            g=Geometry(name,load(name))
            component=g.component(anchor or ANCHORS[name],name in WATER)
            if not all(tuple(ports[key][field]) in component and max(ports[key][field]) <= 127 for field in ['tile','approach']):
                # Migrate previously selected native door-behavior tiles;
                # those cause forced exit steps and aren't stable landings.
                del ports[key]
        if key not in ports:
            g=Geometry(name,load(name))
            if isinstance(target,str):
                target={'N':(g.w//2,0),'S':(g.w//2,g.h-1),'W':(0,g.h//2),'E':(g.w-1,g.h//2)}[target]
            ports[key]=g.port(target,anchor or ANCHORS[name],name in WATER,reserved.get(name,[]))
        p=ports[key]
        reserved.setdefault(name,[]).extend([tuple(p['tile']),tuple(p['approach'])])
        return p

    def endpoint(key,name,p,destination,landing,requirements,label):
        script='PoxRegion_'+key
        reserved.setdefault(name,[])
        d=load(name)
        # A portal often represents a visible plaza/road throat rather than a
        # one-cell doorway.  Cover only the immediately adjacent lanes that
        # have the same approach geometry.  The hard width cap keeps a broad
        # walkable plaza from becoming an invisible whole-map teleport, while
        # the occupancy checks protect signs, NPCs, warps, and other portals.
        g=Geometry(name,d)
        water=name in WATER
        dx,dy=DIRECTIONS[p['direction']]
        px,py=-dy,dx
        occupied={(o['x'],o['y']) for o in d.get('object_events',[])}
        occupied |= {(w['x'],w['y']) for w in d.get('warp_events',[])}
        physical_occupied=set(occupied)
        occupied |= set(reserved[name])
        # port() reserves its own canonical pair so another endpoint cannot
        # select it; that reservation must not suppress this endpoint's
        # canonical trigger.
        occupied.discard(tuple(p['tile']))
        occupied.discard(tuple(p['approach']))
        # Return-mouth helper endpoints (for example Underground Path) are
        # intentionally not regional anchors; their approach is the only
        # required component seed.
        component=g.component(ANCHORS.get(name,p['approach']),water)
        trigger_tiles=[]
        lanes=(0,-1,1) if key[:-2] in LANE_PORTALS else (0,)
        # Rustboro's stone road has five passable approach rows (8..12);
        # the three-lane cap left both outer rows at a dead end.
        if key == 'rustboro_route44_a':
            lanes=(0,-1,1,-2,2)
        if key == 'route7_route103_a':
            # Route 7's west road is four rows wide (4..7); +2 is row 4.
            lanes=(0,-1,1,2)
        if key[:-2] in SEAM_TRAILS:
            # Every edge tile that crosses the connection must be gated.
            span=g.h if dx else g.w
            lanes=tuple(range(-span,span))
        # An object/warp on the canonical mouth is an intentional physical
        # gate (Route 44/Mt. Moon and similar blockers). Never route around it
        # through a newly expanded invisible lane.
        canonical_blocked=(tuple(p['tile']) in physical_occupied or
                           tuple(p['approach']) in physical_occupied)
        for lane in lanes:
            tx,ty=p['tile'][0]+px*lane,p['tile'][1]+py*lane
            ax,ay=tx-dx,ty-dy
            if key[:-2] in SEAM_TRAILS:
                if (tx,ty) in component and g.passable(tx,ty,water):
                    trigger_tiles.append((tx,ty))
                continue
            if lane != 0 and canonical_blocked:
                continue
            if lane != 0 and ((tx,ty) in occupied or (ax,ay) in occupied):
                continue
            if (tx,ty) not in component or (ax,ay) not in component:
                continue
            if not g.passable(tx,ty,water) or not g.passable(ax,ay,water):
                continue
            trigger_tiles.append((tx,ty))
        # Keep the central lane first for deterministic generated output.
        trigger_tiles.sort(key=lambda t: (abs((t[0]-p['tile'][0])*px+(t[1]-p['tile'][1])*py), t[1], t[0]))
        # Remove stale copies before adding the current geometry-derived set.
        d['coord_events']=[c for c in d.get('coord_events',[]) if c.get('script') != script]
        d['coord_events'] += [dict(type='trigger',x=x,y=y,elevation=0,var='VAR_POX_PORTAL_TRIGGER',var_value=0,script=script)
                              for x,y in trigger_tiles]
        save(name,d)
        if key[:-2] in SEAM_TRAILS:
            # Open: fall through without locking so the walk is not interrupted.
            # Closed: refuse and step the player back off the seam.
            back={'E':'walk_left','W':'walk_right','N':'walk_down','S':'walk_up'}[p['direction']]
            body=f'{script}::\n\tgoto_if_unset FLAG_POX_TRIGGERS_ENABLED, {script}_Open\n'
            for flag in requirements:
                body+=f'\tgoto_if_unset {flag}, {script}_Closed\n'
            closed_text={'PoxRegion_route119_fortree_a':'Pox_Text_WI_CrossingClosed','PoxRegion_lavender_harbor_a':'PoxFrontier_Text_HarborClosed','PoxRegion_harbor_frontier_a':'PoxFrontier_Text_HarborClosed',
                         'PoxRegion_rustboro_route44_a':'PoxRegion_Route44BadgeText'}.get(script,'PoxRegion_ClosedText')
            body+=(f'{script}_Open::\n\tend\n{script}_Closed::\n\tlockall\n\tmsgbox {closed_text}, MSGBOX_DEFAULT\n'
                   f'\tapplymovement OBJ_EVENT_ID_PLAYER, {script}_StepBack\n\twaitmovement 0\n\treleaseall\n\tend\n'
                   f'{script}_StepBack:\n\t{back}\n\tstep_end')
            scripts.append(body)
            records.append(dict(id=key,source=name,destination=destination,**p,landing=landing,requires=requirements,label=label,seam=True))
            return
        body=f'{script}::\n\tlockall\n\tgoto_if_unset FLAG_POX_TRIGGERS_ENABLED, {script}_Open\n'
        for flag in requirements:
            body+=f'\tgoto_if_unset {flag}, {script}_Closed\n'
        body+=f'{script}_Open::\n\twarp {mid(destination)}, {landing[0]}, {landing[1]}\n\twaitstate\n\treleaseall\n\tend\n'
        # Rejection returns to the adjacent approach, never across the gate.
        # Gates with an authored refusal (a person at the barrier) name it here.
        closed_text={'PoxRegion_route119_fortree_a':'Pox_Text_WI_CrossingClosed','PoxRegion_lavender_harbor_a':'PoxFrontier_Text_HarborClosed','PoxRegion_harbor_frontier_a':'PoxFrontier_Text_HarborClosed'}.get(script,'PoxRegion_ClosedText')
        body+=f'{script}_Closed::\n\tmsgbox {closed_text}, MSGBOX_DEFAULT\n\twarp {mid(name)}, {p["approach"][0]}, {p["approach"][1]}\n\twaitstate\n\treleaseall\n\tend'
        scripts.append(body)
        records.append(dict(id=key,source=name,destination=destination,**p,landing=landing,requires=requirements,label=label))
        # A visible sign next to the approach identifies every authored trail.
        g=Geometry(name,load(name));x,y=p['approach']
        occupied={(o['x'],o['y']) for o in load(name).get('object_events',[])}
        candidates=[] if name in extra_frlg or key[:-2] in SIGNLESS_TRAILS or key in SIGNLESS_ENDPOINTS else [(x+dx,y+dy) for dx,dy in DIRECTIONS.values() if g.passable(x+dx,y+dy,False) and (x+dx,y+dy) not in reserved[name] and (x+dx,y+dy) not in occupied and sum(g.passable(x+dx+ddx,y+dy+ddy,False) for ddx,ddy in DIRECTIONS.values())>=3]
        trigger_tiles={(c['x'],c['y']) for c in d['coord_events']}
        candidates=[c for c in candidates if tuple(p['approach']) in g.component(ANCHORS.get(name,p['approach']),name in WATER,occupied | trigger_tiles | {c})]
        if candidates:
            sx,sy=candidates[0];d=load(name)
            d['bg_events']=[b for b in d.get('bg_events',[]) if b.get('script') != script+'_Sign']
            d['bg_events'].append(dict(type='sign',x=sx,y=sy,elevation=0,player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',script=script+'_Sign'))
            d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_SIGN',x=sx,y=sy,elevation=0,movement_type='MOVEMENT_TYPE_NONE',movement_range_x=0,movement_range_y=0,trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',script=script+'_Sign',flag='0'))
            save(name,d)
            text=sign_text.get(key, f'{label[:30]}\\nMarked passage ahead.\\p{sign_origin(name)}.$')
            scripts.append(f'{script}_Sign::\n\tmsgbox {script}_Text, MSGBOX_SIGN\n\tend\n{script}_Text::\n\t.string "{text}"')

    for key,a,at,b,bt,requirements in TRAILS:
        overrides={('route2_rustboro','Route2_Frlg'):((6,0),(6,5)),
                   ('route103_cinnabar','Route103'):((75,15),(78,11))}
        pa_target,pa_anchor=overrides.get((key,a),(at,None))
        pa=port(key+'_a',a,pa_target,pa_anchor)
        pb=port(key+'_b',b,bt)
        endpoint(key+'_a',a,pa,b,pb['approach'],requirements,b.replace('_hns','').replace('_Frlg','').replace('PlasticOx_',''))
        if key in SEAM_TRAILS:
            # The connection is the return path; drop any old reverse portal.
            d=load(b); script='PoxRegion_'+key+'_b'
            d['coord_events']=[c for c in d['coord_events'] if c.get('script')!=script]
            for field in ('object_events','bg_events'):
                d[field]=[o for o in d[field] if o.get('script')!=script+'_Sign']
            save(b,d)
            continue
        # Native ledges plus no reverse transition preserve the downhill return.
        if key not in ONE_WAY_TRAILS:
            endpoint(key+'_b',b,pb,a,pa['approach'],requirements,a.replace('_hns','').replace('_Frlg','').replace('PlasticOx_',''))

    # A badge-hidden object on the Route 44 portal tile physically blocks the
    # Mt. Moon transition from every adjacent approach while
    # preserving the portal itself for old saves that already have the badge.
    d=load('Route44_hns')
    if not any(o.get('script') == 'PoxRoute44_MtMoonGate' for o in d['object_events']):
        d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_HIKER',x=68,y=13,elevation=0,
            movement_type='MOVEMENT_TYPE_FACE_LEFT',movement_range_x=0,movement_range_y=0,
            trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
            script='PoxRoute44_MtMoonGate',flag='FLAG_BADGE01_GET'))
    save('Route44_hns',d)

    # PU acquisitions retain their dedicated script implementations while this
    # generator owns stable, reachable placements and physical door routing.
    active.update({'MtMoon_1F_Frlg','MtMoon_B1F_Frlg','MtMoon_B2F_Frlg'})
    for name, index, script, gfx in [
        ('Route33_hns', 1, 'POX_PU_MailRecipient', 'OBJ_EVENT_GFX_HIKER'),
        ('Route35_hns', 6, 'POX_PU_MailGuard', 'OBJ_EVENT_GFX_MAN_3'),
        ('NationalPark_Normal_hns', 1, 'NationalPark_Normal_EventScript_Npc3', 'OBJ_EVENT_GFX_GAMEBOY_KID'),
    ]:
        d=load(name)
        d['object_events'][index].update(script=script,graphics_id=gfx,flag='0',
            trainer_type='TRAINER_TYPE_NONE',movement_type='MOVEMENT_TYPE_FACE_DOWN')
        if name == 'NationalPark_Normal_hns':
            d['object_events'][index].update(x=35,y=28,elevation=3)
        save(name,d)
    # Goldenrod's donor interiors and city doors are restored by goldenrod.install
    # below; the former shared Game Corner doorway is now the south Underground.
    # Headbutt populations hang on visible, already-solid trees at the edge of
    # each area's connected walkable component. A facing trigger lets the
    for name, x, y in [('IlexForest_hns',39,7),('Route33_hns',8,17),('Route35_hns',14,4),
                       ('NationalPark_Normal_hns',40,22),('Route36_hns',39,2),
                       ('Route115',20,66)]:
        d=load(name)
        d['bg_events']=[b for b in d.get('bg_events',[]) if b.get('script') != 'PlasticOx_EventScript_HeadbuttTree']
        d['bg_events'].append(dict(type='sign',x=x,y=y,elevation=0,
            player_facing_dir='BG_EVENT_PLAYER_FACING_ANY',
            script='PlasticOx_EventScript_HeadbuttTree'))
        save(name,d)
    d=load('MauvilleCity_GameCorner')
    d['object_events'][3]['script']='POX_PU_CoinPrizes'
    save('MauvilleCity_GameCorner',d)
    # Restore the donor's three-way junction before placing these objects:
    # Sudowoodo blocks both Route 37 and the eastern road, while a hiker
    # asleep across the eastern branch holds it shut until Winona's badge.
    d=load('Route36_hns')
    d['object_events']=[o for o in d['object_events'] if o.get('script') not in ('Pox_Sudowoodo', 'Route36_EventScript_Snorlax', 'Route36_EventScript_Sleeper')]
    d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_SUDOWOODO',x=39,y=19,elevation=3,
        movement_type='MOVEMENT_TYPE_NONE',movement_range_x=0,movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
        script='Pox_Sudowoodo',flag='FLAG_POX_SUDOWOODO_CLEARED'))
    d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_HIKER',x=43,y=19,elevation=3,
        movement_type='MOVEMENT_TYPE_FACE_DOWN',movement_range_x=0,movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
        script='Route36_EventScript_Sleeper',flag='FLAG_POX_ROUTE36_SLEEPER_MOVED'))
    save('Route36_hns',d)
    # Permanently close Lavender's unused southern road.
    # Cover all three walkable tiles; local scripts own the closure dialogue.
    for name, y, xs, script in [
        ('LavenderTown_hns', 24, (13, 14, 15), 'LavenderTown_EventScript_SouthRoadClosed'),
    ]:
        d=load(name)
        # Each guard in the line gets its own script (no two NPCs share dialogue).
        d['object_events']=[o for o in d['object_events'] if not o.get('script','').startswith(script)]
        for i,x in enumerate(xs):
            d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_MAN_3',x=x,y=y,elevation=3,
                movement_type='MOVEMENT_TYPE_FACE_UP',movement_range_x=0,movement_range_y=0,
                trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
                script=script if i==0 else f'{script}_{i+1}',flag='0'))
        save(name,d)
    # Route 44's gate handler and dialogue are authored in its local scripts.

    # Saffron's gatehouses: native arrow doorways and FRLG gate rooms.
    for key,a,a_xy,room,a_warps,b,b_xy,b_warps,requirements,back in GATE_ROOMS:
        ids={}
        for name,doors,warps in [(a,a_xy,a_warps),(b,b_xy,b_warps)]:
            d=load(name)
            for xy in ([doors] if isinstance(doors,tuple) else doors):
                warp=dict(x=xy[0],y=xy[1],elevation=3,dest_map=mid(room),dest_warp_id=str(warps[0]))
                at=[i for i,w in enumerate(d['warp_events']) if (w['x'],w['y'])==tuple(xy)]
                if at:
                    d['warp_events'][at[0]]=warp
                else:
                    d['warp_events'].append(warp)
                ids.setdefault(name,at[0] if at else len(d['warp_events'])-1)
            save(name,d)
        r=load(room)
        r['region']='REGION_HOENN'
        hns=room in HNS_GATE_ROOMS
        if hns and len(r['warp_events'])<2:
            r['warp_events']=[dict(x=7,y=1,elevation=3,dest_map='',dest_warp_id='0'),
                              dict(x=7,y=9,elevation=3,dest_map='',dest_warp_id='0')]
        for i in a_warps:
            r['warp_events'][i].update(dest_map=mid(a),dest_warp_id=str(ids[a]))
        for i in b_warps:
            r['warp_events'][i].update(dest_map=mid(b),dest_warp_id=str(ids[b]))
        guard='PoxRegion_'+key+'_Guard'
        if key == 'saffron_route34':
            r['object_events'][0]['graphics_id'] = 'OBJ_EVENT_GFX_SCIENTIST'
        r['object_events'][0].update(script=guard+'Talk',movement_type='MOVEMENT_TYPE_FACE_RIGHT' if hns else 'MOVEMENT_TYPE_FACE_DOWN',
                                     movement_range_x=0,movement_range_y=0)
        line=[(x,5) for x in range(5,10)] if hns else [(6,y) for y in (4,5,6)]
        r['coord_events']=[dict(type='trigger',x=x,y=y,elevation=3,var='VAR_POX_PORTAL_TRIGGER',var_value=0,script=guard)
                           for x,y in line]
        save(room,r)
        closed,talk,opened=GATE_TEXT[key]
        body=f'{guard}::\n\tgoto_if_unset FLAG_POX_TRIGGERS_ENABLED, {guard}_Open\n'
        for flag in requirements:
            body+=f'\tgoto_if_unset {flag}, {guard}_Closed\n'
        body+=(f'{guard}_Open::\n\tend\n{guard}_Closed::\n\tlockall\n\tmsgbox {guard}_ClosedText, MSGBOX_DEFAULT\n'
               f'\tclosemessage\n\tapplymovement OBJ_EVENT_ID_PLAYER, {guard}_StepBack\n\twaitmovement 0\n\treleaseall\n\tend\n'
               f'{guard}_StepBack:\n\t{back}\n\tstep_end\n'
               f'{guard}Talk::\n')
        for flag in requirements:
            body+=f'\tgoto_if_unset {flag}, {guard}Talk_Closed\n'
        body+=(f'\tmsgbox {guard}_OpenText, MSGBOX_NPC\n\tend\n'
               f'{guard}Talk_Closed::\n\tmsgbox {guard}_TalkText, MSGBOX_NPC\n\tend\n'
               f'{guard}_ClosedText::\n\t.string "{closed}"\n'
               f'{guard}_TalkText::\n\t.string "{talk}"\n'
               f'{guard}_OpenText::\n\t.string "{opened}"')
        scripts.append(body)

    # Route 2 retains its native gatehouses, local buildings and cave mouth.
    # Ilex's north threshold uses a dedicated, visually identical north-arrow
    # metatile installed by agent/fix_ilex_north_gate.py. Keep this a native
    # reciprocal door warp rather than an invisible coordinate-script portal.
    south,north=route2_rooms[1],route2_rooms[0]
    d=load('Route2_Frlg')
    d['object_events']=[o for o in d['object_events'] if o.get('type')!='clone']
    d['warp_events'][3].update(dest_map=mid('DarkCave_SouthSide_hns'),dest_warp_id='0')
    for o in d['object_events']:
        if o.get('script')=='Route2_EventScript_ItemEther':
            o.update(script='PoxRoute2_Ether',flag='FLAG_POX_ROUTE2_ETHER')
        if o.get('script')=='Route2_EventScript_ItemParalyzeHeal':
            o.update(script='PoxRoute2_ParalyzeHeal',flag='FLAG_POX_ROUTE2_PARALYZE_HEAL')
    save('Route2_Frlg',d)
    d=load('DarkCave_SouthSide_hns');d['warp_events'][0].update(dest_map=mid('Route2_Frlg'),dest_warp_id='3');save('DarkCave_SouthSide_hns',d)
    d=load(south);d['warp_events'][3].update(dest_map=mid('IlexForest_hns'),dest_warp_id='0');save(south,d)
    d=load(north)
    for w in d['warp_events'][:3]:w.update(dest_map=mid('IlexForest_hns'),dest_warp_id='1')
    save(north,d)
    d=load('IlexForest_hns')
    d['warp_events']=[dict(x=22,y=63,elevation=0,dest_map=mid(south),dest_warp_id='3'),dict(x=20,y=15,elevation=0,dest_map=mid(north),dest_warp_id='1')]
    d['coord_events']=[e for e in d.get('coord_events',[]) if e.get('script') != 'PoxRegion_ilex_route2_north']
    d['object_events']=[e for e in d.get('object_events',[]) if e.get('script') != 'PoxRegion_ilex_route2_north_Sign']
    d['bg_events']=[e for e in d.get('bg_events',[]) if e.get('script') != 'PoxRegion_ilex_route2_north_Sign']
    save('IlexForest_hns',d)
    scripts.extend(['PoxRoute2_Ether::\n\tfinditem ITEM_ETHER\n\tend','PoxRoute2_ParalyzeHeal::\n\tfinditem ITEM_PARALYZE_HEAL\n\tend'])
    # Route 2 and Rustboro share a real north/south camera seam. Before Ilex is
    # complete, a visible ranger occupies the one-tile trail; the normal object
    # flag rule removes him once the objective is complete.
    d=load('Route2_Frlg')
    if not any(o.get('script') == 'PoxRoute2_RustboroGate' for o in d['object_events']):
        d['object_events'].append(dict(graphics_id='OBJ_EVENT_GFX_HIKER',x=8,y=0,elevation=3,
            movement_type='MOVEMENT_TYPE_FACE_DOWN',movement_range_x=0,movement_range_y=0,
            trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
            script='PoxRoute2_RustboroGate',flag='FLAG_POX_STORY_ILEX'))
    save('Route2_Frlg',d)
    scripts.append('PoxRoute2_RustboroGate::\n\tmsgbox PoxRoute2_RustboroGate_Text, MSGBOX_NPC\n\tend\n'
                   'PoxRoute2_RustboroGate_Text::\n\t.string "RUSTBORO will have to wait.\\nTake the ILEX FOREST trail first.\\pWatch those roots in the woods.\\nThey nearly tripped me twice!$"')
    # Gatehouse and trade-house actors and scripts are authored in local maps;
    # do not replace the house trade or the gate guards with shared dialogue.
    # The imported HNS trade house has one real exit mat at (4, 8), not
    # the three-tile FRLG exit strip. (4, 7) is ordinary floor: a warp there
    # threw the player back outside on the first step into the room. Keep the
    # exterior and interior indices reciprocal so entering and leaving cannot
    # strand the player.
    d=load('Route2_Frlg')
    d['warp_events'][4]['dest_warp_id']='0'
    save('Route2_Frlg',d)
    d=load('Route2_House_Frlg')
    d['warp_events']=[
        dict(x=4,y=8,elevation=0,dest_map=mid('Route2_Frlg'),dest_warp_id='4'),
    ]
    save('Route2_House_Frlg',d)
    scripts.append('PoxRoute2_Local::\n\tmsgbox PoxRoute2_LocalText, MSGBOX_NPC\n\tend\nPoxRoute2_LocalText::\n\t.string "I keep losing at this game.\\nThe other kid picks ALAKAZAM!\\pDo you think a real POKéMON\\nbattle would be easier?$"')
    header=read('include/constants/plastic_ox_flags.h')
    for name,index in [('ETHER',58),('PARALYZE_HEAL',59)]:
        flag='FLAG_POX_ROUTE2_'+name
        if '#define '+flag+' ' not in header:
            header=header.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H',f'#define {flag} (POX_HIDDEN_ITEMS_BASE + {index})\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
    put('include/constants/plastic_ox_flags.h',header)
    encounters=json.loads(read('src/data/wild_encounters.json'))
    for group in encounters['wild_encounter_groups']:
        for entry in group.get('encounters',[]):
            if entry.get('map')=='MAP_ROUTE31_HNS':
                entry['map']='MAP_ROUTE2'
    put('src/data/wild_encounters.json',json.dumps(encounters,indent=2)+'\n')
    put(path,json.dumps(ports,indent=2)+'\n')
    put('plastic_ox/alpha/region_manifest.json',json.dumps({'version':7,'donor_revision':'44f50eedefe58691b0444973e4138e9190d8fafc','transitions':records,'native_seams':{n:sorted(v) for n,v in keep.items()}},indent=2)+'\n')
    # Native local callbacks remain for puzzles; outdoor story callbacks are
    # replaced by explicit v7 arrival state to prevent source-region quests.
    for name in sorted(active):
        p=f'data/maps/{name}/scripts.inc'
        old=read(p)
        callback='PoxRegion_Arrival_'+name
        header=f'{name}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, {callback}\n\t.byte 0'
        if name=='Route119':
            # Arriving from the Ecruteak east gate on (18,138): face up the
            # route, away from the south-edge gate triggers.
            header=header.replace('\t.byte 0','\tmap_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, Route119_OnWarp\n\t.byte 0')
        if name=='CinnabarIsland_Frlg':
            old=header+'\n\nCinnabarIsland_EventScript_IslandSign::\n\tmsgbox CinnabarIsland_Text_IslandSign, MSGBOX_SIGN\n\tend\nCinnabarIsland_Text_IslandSign::\n\t.string "CINNABAR ISLAND\\nThe Fiery Town of Burning Desire$"\n\nCinnabarIsland_EventScript_PokemonLabSign::\n\tmsgbox CinnabarIsland_Text_PokemonLabSign, MSGBOX_SIGN\n\tend\nCinnabarIsland_Text_PokemonLabSign::\n\t.string "POKéMON LAB$"\n\nCinnabarIsland_EventScript_GymSign::\n\tmsgbox CinnabarIsland_Text_GymSign, MSGBOX_SIGN\n\tend\nCinnabarIsland_Text_GymSign::\n\t.string "CINNABAR ISLAND POKéMON GYM$"\n'
        elif old:
            old=re.sub(r'\A.*?\t.byte 0',lambda _:header,old,count=1,flags=re.S)
        else:
            old=header+'\n'
        put(p,old)
        body=callback+'::\n'
        if name=='FortreeCity':
            body+='\tsetflag FLAG_HIDE_FORTREE_CITY_KECLEON\n\tsetflag FLAG_KECLEON_FLED_FORTREE\n\tgoto_if_unset FLAG_POX_TRIGGERS_ENABLED, '+callback+'_Reached\n\tgoto_if_unset FLAG_POX_STORY_WEATHER, '+callback+'_End\n'+callback+'_Reached::\n\tsetflag FLAG_POX_REACHED_FORTREE\n'
        if name=='Route119':
            body+='\tsetflag FLAG_HIDE_ROUTE_119_TEAM_AQUA\n\tsetflag FLAG_HIDE_ROUTE_119_RIVAL\n\tsetflag FLAG_HIDE_ROUTE_119_RIVAL_ON_BIKE\n'
        if name=='Route24_hns':
            # The beaten Rocket walked off toward Rustboro; keep him gone.
            body+='\tcall_if_defeated TRAINER_PLASTIC_OX_ROUTE24_ROCKET, Route24_EventScript_HideRocket\n'
        if name=='Route34_hns':
            # Day-care yard: show the deposited Pokemon (Route117 parity).
            body+='\tcall Route34_EventScript_ShowDaycareMons\n'
        if name.startswith('PlasticOx_Route20'):
            body+='\tcall_if_unset FLAG_STOPPED_SEAFOAM_B3F_CURRENT, Route20_EventScript_ResetSeafoamBouldersForB3F\n\tcall_if_unset FLAG_STOPPED_SEAFOAM_B4F_CURRENT, Route20_EventScript_ResetSeafoamBouldersForB4F\n'
        body+=callback+'_End::\n\tend'
        scripts.append(body)
    put('data/scripts/plastic_ox_region.inc',remap('@ Generated by plastic_ox/alpha/region_v7.py\n\n'+'\n\n'.join(scripts)+'\n'))
    s=read('data/event_scripts.s')
    marker='@ Plastic Ox v7 FRLG modules (Emerald inclusion).'
    if marker not in s:
        s+='\n'+marker+'\n.if !IS_FRLG\n'+''.join(f'\t.include "data/maps/{n}/scripts.inc"\n' for n in ['Route1_Frlg','Route8_Frlg','Route19_Frlg','Route20_Frlg','Route21_North_Frlg','Route21_South_Frlg','CinnabarIsland_Frlg']+extra_frlg)+'.endif\n'
    s=s.replace('.if GAME_VERSION == VERSION_EMERALD','.if !IS_FRLG')
    mansion_common='.if !IS_FRLG\n\t.include "data/scripts/pokemon_mansion.inc"\n.endif\n'
    if mansion_common not in s:
        s+='\n'+mansion_common
    for name in ['Route2_Frlg','Route21_North_Frlg','Route21_South_Frlg','CinnabarIsland_Frlg']+story_frlg+route2_rooms:
        line=f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in s[s.index(marker):]:
            s+='\n.if !IS_FRLG\n'+line+'.endif\n'
    for p in ['data/scripts/plastic_ox_region.inc','data/maps/PlasticOx_Harbor/scripts.inc','data/maps/PlasticOx_Route20West/scripts.inc','data/maps/PlasticOx_Route20East/scripts.inc']:
        line=f'\t.include "{p}"\n'
        if line not in s:
            s+=line
    put('data/event_scripts.s',s)
    from trees import install as install_fruit_trees
    install_fruit_trees()

    from mt_moon import install as install_mt_moon
    install_mt_moon(read, put)
    from goldenrod import install as install_goldenrod
    install_goldenrod(read, put)
    from ecruteak import install as install_ecruteak
    install_ecruteak(read, put)
    from national_park import install as install_national_park
    install_national_park(read, put)
    from johto_outdoors import install as install_johto_outdoors
    install_johto_outdoors(read, put)

    from cinnabar import install as install_cinnabar
    install_cinnabar(read, put)
    from seafoam import install as install_seafoam
    install_seafoam(read, put)

    from league import install as install_league
    install_league(read, put)

    from tournament import install as install_tournament
    install_tournament(read, put)
    # Route 36's south path into the Ruins of Alph gatehouse (ruins_of_alph.py).
    # One researcher stands in the middle lane and step triggers cover the two
    # beside him; the local script turns the player back until the Cinnabar
    # archives are read (FLAG_POX_STORY_MANSION), then he walks into the
    # gatehouse and FLAG_POX_HIDE_RUINS_RESEARCHER keeps him off the route.
    # Runs after national_park.install so the park door stays Route 36 warp 0
    # and the three gate lanes are warps 1-3.
    path='data/maps/Route36_hns/map.json'
    d=json.loads(read(path))
    ruins=('Route36_EventScript_RuinsGateClosed','Route36_EventScript_RuinsResearcher')
    d['object_events']=[o for o in d['object_events'] if not o.get('script','').startswith(ruins)]
    d['object_events'].append(dict(local_id='LOCALID_POX_RUINS_RESEARCHER',graphics_id='OBJ_EVENT_GFX_SCIENTIST_1',
        x=56,y=24,elevation=3,movement_type='MOVEMENT_TYPE_FACE_UP',movement_range_x=0,movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE',trainer_sight_or_berry_tree_id='0',
        script='Route36_EventScript_RuinsResearcher',flag='FLAG_POX_HIDE_RUINS_RESEARCHER'))
    d['coord_events']=[c for c in d['coord_events'] if not c.get('script','').startswith(ruins)]
    d['coord_events']+=[dict(type='trigger',x=x,y=24,elevation=3,var='VAR_POX_PORTAL_TRIGGER',var_value=0,
        script='Route36_EventScript_RuinsResearcherStep') for x in (55,57)]
    gate='MAP_GATE_RUINS_OF_ALPH_ROUTE36_HNS'
    d['warp_events']=[w for w in d['warp_events'] if w['dest_map']!=gate]
    d['warp_events']+=[dict(x=x,y=25,elevation=0,dest_map=gate,dest_warp_id='0') for x in (55,56,57)]
    put(path,json.dumps(d,indent=2)+'\n')
    from ruins_of_alph import install as install_ruins_of_alph
    install_ruins_of_alph(read, put)

    from ecruteak_repairs import install as repair_ecruteak
    repair_ecruteak(read, put)
    from tin_tower import install as install_tin_tower
    install_tin_tower(read, put)
    from meteor_falls import install as install_meteor_falls
    install_meteor_falls(read, put)
    from celebi import install as install_celebi
    install_celebi(read, put)
    from mart_repairs import install as repair_marts
    repair_marts(read, put)
    from lavender import install as install_lavender
    install_lavender(read, put)
    from south_isles import install as install_south_isles
    install_south_isles(read, put)
    from clear_bell import install as install_clear_bell
    install_clear_bell(read, put)
    from saffron import install as install_saffron
    install_saffron(read, put)
    from frontier import install as install_frontier
    install_frontier(read, put)
