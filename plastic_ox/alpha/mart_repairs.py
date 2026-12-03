"""Restore imported clerks, include affordable Leftovers in ordinary shops, and
spread the specialty balls and trade-evolution items across the city marts."""
import json,re
from pathlib import Path
from local_dialogue import replace
ROOT=Path(__file__).resolve().parents[2]

# Extra stock per pokemart label. The Johto apricorn balls (600 each, set in
# src/data/items.h) lean toward the Johto shops; Goldenrod's are in goldenrod/services.inc. Balls go after the last ball already on the
# shelf, everything else just before Leftovers. Evolution items follow
# pox_progression.ITEM_CHECKPOINT; the Link Cord (Cinnabar) is what actually
# triggers a trade evolution, held item or not.
EXTRA_STOCK={
    'Mart_Johto_hns_Pokemart':['ITEM_FRIEND_BALL'],
    'RustboroCity_Mart_Pokemart_Basic':['ITEM_NEST_BALL'],
    'RustboroCity_Mart_Pokemart_Expanded':['ITEM_NEST_BALL'],
    'FortreeCity_Mart_Pokemart':['ITEM_NET_BALL','ITEM_LURE_BALL','ITEM_KINGS_ROCK'],
    'LavenderTown_Mart_Items':['ITEM_REPEAT_BALL'],
    'CinnabarIsland_Mart_Items':['ITEM_DIVE_BALL','ITEM_LINKING_CORD','ITEM_DEEP_SEA_TOOTH','ITEM_DEEP_SEA_SCALE'],
    'MossdeepCity_Mart_Pokemart':['ITEM_LURE_BALL','ITEM_METAL_COAT','ITEM_DRAGON_SCALE'],
    'BlackthornCity_Mart_Pokemart':['ITEM_TIMER_BALL','ITEM_REPEAT_BALL','ITEM_HEAVY_BALL','ITEM_LEVEL_BALL'],
}
# Clerks with no stock of their own: Ecruteak keeps the shared regional shelf,
# Saffron gets its own so Silph's Up-Grade is sold next door to Silph.
CLERK_SCRIPT={'Mart_Kanto_hns':'PoxSaffronMart'}
REGIONAL=['ITEM_POKE_BALL','ITEM_GREAT_BALL','ITEM_SUPER_POTION','ITEM_HYPER_POTION','ITEM_REVIVE','ITEM_FULL_HEAL','ITEM_REPEL','ITEM_LEFTOVERS']

def add_extra(block,items):
    lines=block.splitlines(keepends=True)
    for item in items:
        line=f'\t.2byte {item}\n'
        if line in lines:continue
        if item.endswith('_BALL'):
            at=max((i+1 for i,l in enumerate(lines) if l.strip().endswith('_BALL')),default=0)
        else:
            at=next((i for i,l in enumerate(lines) if 'ITEM_LEFTOVERS' in l or 'ITEM_NONE' in l),len(lines))
        lines.insert(at,line)
    return ''.join(lines)

def shelf(name,label,items):
    return f'''{name}::
\tlock
\tfaceplayer
\tmessage gText_HowMayIServeYou
\twaitmessage
\tpokemart {label}
\tmsgbox gText_PleaseComeAgain, MSGBOX_DEFAULT
\trelease
\tend
\t.align 2
{label}:
'''+''.join(f'\t.2byte {i}\n' for i in items)+'\t.2byte ITEM_NONE\n'

def stock(m):
    block=add_extra(m[2],EXTRA_STOCK.get(m[1].strip().rstrip(':'),[]))
    if 'ITEM_LEFTOVERS' not in block:
        if 'ITEM_NONE' in block:
            block=block.replace('.2byte ITEM_NONE','.2byte ITEM_LEFTOVERS\n\t.2byte ITEM_NONE')
        else:
            block += '\t.2byte ITEM_LEFTOVERS\n'
    return m[1]+block

def install(read,put):
    for path in sorted((ROOT/'data/maps').glob('*/scripts.inc')):
        p=str(path.relative_to(ROOT));s=read(p);s=replace(s,path.parent.name)
        # Existing marts retain their stock; append Leftovers to item tables only.
        for label in (re.findall(r'^\s*pokemart (\w+)',s,re.M) if ('Mart' in path.parent.name or 'DepartmentStore' in path.parent.name) else []):
            pattern=r'('+re.escape(label)+r':+\n)((?:\s*\.2byte[^\n]+\n)+)'
            s=re.sub(pattern,stock,s)
        if 'Mart' in path.parent.name:
            mp=str((path.parent/'map.json').relative_to(ROOT));d=json.loads(read(mp));changed=False
            for o in d['object_events']:
                if 'MART_EMPLOYEE' in o['graphics_id'] and 'pokemart' not in s:
                    o['script']=CLERK_SCRIPT.get(path.parent.name,'PoxRegionalMart');changed=True
            if changed:put(mp,json.dumps(d,indent=2)+'\n')
        if s!=read(p):put(p,s)
    for p in ['data/scripts/plastic_ox_goldenrod.inc','data/scripts/plastic_ox_league.inc']:
        s=read(p)
        for label in re.findall(r'^\s*pokemart (\w+)',s,re.M):
            # Department Store floors and vending machines keep curated, themed stock.
            if label.startswith(('PoxGoldenrod_Shop','PoxGoldenrod_Vending')):continue
            s=re.sub(r'('+label+r':+\n)((?:\s*\.2byte[^\n]+\n)+)',stock,s)
        put(p,s)
    p='data/scripts/plastic_ox_regional_mart.inc'
    put(p,shelf('PoxRegionalMart','PoxRegionalMart_Stock',add_extra(''.join(f'\t.2byte {i}\n' for i in REGIONAL),['ITEM_TIMER_BALL','ITEM_FAST_BALL','ITEM_LEVEL_BALL']).replace('\t.2byte ','').split())
        +'\n'+shelf('PoxSaffronMart','PoxSaffronMart_Stock',add_extra(''.join(f'\t.2byte {i}\n' for i in REGIONAL),['ITEM_LUXURY_BALL','ITEM_TIMER_BALL','ITEM_UPGRADE']).replace('\t.2byte ','').split()))
    p='data/event_scripts.s';s=read(p);line='\t.include "data/scripts/plastic_ox_regional_mart.inc"\n'
    if line not in s:put(p,s+'\n'+line)
if __name__=='__main__':install(lambda p:(ROOT/p).read_text(),lambda p,s:(ROOT/p).write_text(s))
