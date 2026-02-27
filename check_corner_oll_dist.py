#!/usr/bin/env python3
"""Analyze corner orientation parity and OLL frequency"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.game import GameEngine

# determine orientation of a U-layer corner in pre-OLL state
# corners defined by positions and their face mapping
corners = {
    'UFL': ('U0','F0','L2'),
    'UFR': ('U2','F2','R0'),
    'UBR': ('U8','B0','R2'),
    'UBL': ('U6','B2','L0'),
}

# orientation rule: suppose target color is U center color (pre-OLL may not be uniform though)
# orientation 0 if sticker at U position equals target; 1 if sticker at right face is target; 2 if sticker at left face is target
# for each corner, faces come in order (U, side1, side2); we treat side1 as the clockwise face from U looking at corner

def corner_twist(pre_cube):
    d = pre_cube.as_dict()
    u_center = d['U4']
    total = 0
    for name, (u_pos, f_pos, l_pos) in corners.items():
        # determine orientation
        if d[u_pos] == u_center:
            twist = 0
        elif d[f_pos] == u_center:
            twist = 1
        elif d[l_pos] == u_center:
            twist = 2
        else:
            # unable to determine (maybe U center color not present?)
            twist = None
        if twist is None:
            # skip? treat as 0
            continue
        total += twist
    return total % 3


def main():
    ge = GameEngine()
    count = {}
    twists_violations = 0
    trials = 500
    for i in range(trials):
        rnd = ge.generate_round()
        oll = rnd['chosen_oll']
        count[oll] = count.get(oll, 0) + 1
        pre_cube = rnd['cube'].copy()
        # pre_OLL state isn't stored; reconstruct by inverting the chosen OLL
        from pll_trainer.pll_db import OLL_SAMPLE, invert_alg
        oll_alg = OLL_SAMPLE.get(oll, '')
        if oll_alg:
            pre = pre_cube.copy()
            pre.apply_sequence(invert_alg(oll_alg))
            twist_mod = pre.corner_twist_parity()
            if twist_mod is None or twist_mod != 0:
                twists_violations += 1
        # solved case trivially has zero twist
    print(f"Generated {trials} rounds")
    print("OLL frequency:")
    for oll, cnt in sorted(count.items(), key=lambda x: -x[1]):
        print(f"  {oll}: {cnt}")
    print(f"corner twist violations: {twists_violations}")

if __name__=='__main__':
    main()
