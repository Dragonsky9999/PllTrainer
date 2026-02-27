#!/usr/bin/env python3
"""Verify corner orientation parity under random moves"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
import random

# corner definitions: name -> tuple of sticker positions in orientation order
# orientation order: first is the reference face (U for U-layer, D for D-layer),
# second and third are the faces obtained by rotating clockwise around that corner.

corner_map = {
    'URF': ('U2','R0','F2'),
    'UFL': ('U0','F0','L2'),
    'ULB': ('U6','L0','B2'),
    'UBR': ('U8','B0','R2'),
    'DFR': ('D2','F8','R6'),
    'DLF': ('D0','L8','F6'),
    'DBL': ('D6','B8','L6'),
    'DRB': ('D8','R8','B6'),
}

# center colors
centers = {'U':'W','R':'R','F':'G','D':'Y','L':'O','B':'B'}


def corner_twist_all(cube):
    d = cube.as_dict()
    total = 0
    for name, positions in corner_map.items():
        ref_pos, pos1, pos2 = positions
        ref_color = d[ref_pos]
        # check which position holds the face center color of the reference face
        face = ref_pos[0]
        target_color = centers[face]
        if ref_color == target_color:
            twist = 0
        elif d[pos1] == target_color:
            twist = 1
        elif d[pos2] == target_color:
            twist = 2
        else:
            # none of the stickers has correct color: cube invalid
            twist = None
        if twist is None:
            # treat as error; count separately
            return None
        total += twist
    return total % 3


def test_random_sequences():
    print("Testing corner orientation parity on random moves")
    for length in (50,100,200):
        c = Cube()
        twists_ok = True
        for _ in range(length):
            move = random.choice(['R','L','U','D','F','B','R','R','U','U'])
            c.apply_sequence(move)
        parity = corner_twist_all(c)
        print(f"After {length} random moves, parity={parity}")
        if parity != 0:
            twists_ok = False
        # also print D layer
        d_colors = {c.as_dict()[f'D{i}'] for i in range(9)}
        print(f"  D layer colors: {d_colors}")
        print(f"  Cube valid? {c.is_valid()}\n")
    return

if __name__=='__main__':
    test_random_sequences()
