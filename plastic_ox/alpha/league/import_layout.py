#!/usr/bin/env python3
"""Reproduce the compact outdoor route from the pinned HNS source geometry."""
import argparse
import os
from pathlib import Path
import struct
import subprocess

REVISION='44f50eedefe58691b0444973e4138e9190d8fafc'
ROOT=Path(__file__).resolve().parents[3]

def seal_landing_pocket(blocks):
    """Close the dead-end grass strip west of the Ecruteak landing (27,48).

    Rows 49-50 at x=19..24 were open but led nowhere (no return trigger, no
    connection), so a player stepping off the landing could wander into a
    walled pocket. Re-tile it as the same two-row tree band used just above
    (rows 46/47), so the landing is a single lane: north up the ridge or
    south through the return band at y=50, x=25..28.
    """
    W=39
    top=blocks[47*W+19:47*W+25];bottom=blocks[46*W+19:46*W+25]
    blocks[48*W+19:48*W+25]=bottom
    blocks[49*W+19:49*W+25]=top
    blocks[50*W+19:50*W+25]=bottom

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path(os.environ.get('POX_HNS_DONOR', ROOT.parent/'pokehns-expansion')));a=p.parse_args()
    def original(name):
        return subprocess.check_output(['git','-C',str(a.source),'show',REVISION+':data/layouts/Route26_hns/'+name])
    blocks=list(struct.unpack('<'+'H'*(39*81),original('map.bin')))[:39*51]
    blocks[50*39:51*39]=blocks[49*39:50*39]
    seal_landing_pocket(blocks)
    out=ROOT/'data/layouts/PlasticOx_VictoryRoad';out.mkdir(parents=True,exist_ok=True)
    (out/'map.bin').write_bytes(struct.pack('<'+'H'*len(blocks),*blocks))
    (out/'border.bin').write_bytes(original('border.bin'))
    print('Route26 northern dry ridge: 39 x 51, HNS border preserved')

if __name__=='__main__':main()
