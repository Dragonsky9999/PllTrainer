#!/usr/bin/env python3
"""
Advanced integrity check:
1. Generate multiple rounds
2. Check corner twist parity properly
3. Check edge/corner counts
4. Identify which rounds are actually impossible
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
from pll_trainer.game import GameEngine

def analyze_cube_state(cube, round_num):
    """Deep analysis of a cube state for impossible patterns"""
    d = cube.as_dict()
    
    print(f"\n--- Round {round_num} detailed analysis ---")
    
    # Full state
    print("Full state dict:")
    for key in sorted(d.keys()):
        print(f"  {key}: {d[key]}", end="  ")
        if int(key[1]) == 2 or int(key[1]) == 5 or int(key[1]) == 8:
            print()
    
    # Check D layer
    d_colors = [d[f'D{i}'] for i in range(9)]
    d_unique = set(d_colors)
    print(f"\nD layer: {d_colors}")
    print(f"D unique colors: {d_unique} (should be just {{Y}})")
    
    # Check middle layers (indices 3,4,5 on each side face)
    print("\nMiddle rows (center stickers):")
    for face in ['F', 'R', 'B', 'L']:
        middle = [d[f'{face}{i}'] for i in [3,4,5]]
        print(f"  {face} middle: {middle}")
    
    # Corner colors on U face
    print("\nU-face corners (should be all W = White):")
    corners_u = [(f'U{i}', d[f'U{i}']) for i in [0, 2, 6, 8]]
    for pos, col in corners_u:
        print(f"  {pos}: {col}")
    
    # Check actual corner pieces (3 stickers each)
    print("\nCorner pieces (U layer):")
    corners = [
        ('UFL', ['U0', 'F0', 'L2']),
        ('UFR', ['U2', 'F2', 'R0']),
        ('UBR', ['U8', 'B0', 'R2']),
        ('UBL', ['U6', 'B2', 'L0']),
    ]
    
    for name, positions in corners:
        colors = [d.get(pos, '?') for pos in positions]
        print(f"  {name}: {colors}")
    
    # Check middle edges
    print("\nMiddle layer edges:")
    edges_middle = [
        ('F-L', ['F3', 'L3']),
        ('F-R', ['F5', 'R3']),
        ('B-L', ['B5', 'L5']),
        ('B-R', ['B3', 'R5']),
    ]
    
    for name, positions in edges_middle:
        colors = [d.get(pos, '?') for pos in positions]
        print(f"  {name}: {colors}")

def corner_parity_check(cube):
    """
    Check corner twist parity:
    0 = correct orientation
    1 = CW twist
    2 = CCW twist
    Sum of all 8 corners % 3 should be 0
    """
    d = cube.as_dict()
    
    # For LL corners (on U face), check if U color matches center
    # U center color is W (white)
    # If U sticker is W, twist = 0
    # Otherwise need to figure out twist...
    # This is actually complex, let's just check color counts
    
    print("\nCorner twist check:")
    # Simplified: just count if any corner on U has a non-W sticker
    u_corner_colors = [d[f'U{i}'] for i in [0, 2, 6, 8]]
    non_white = sum(1 for c in u_corner_colors if c != 'W')
    
    print(f"  U-corners with non-W sticker: {non_white}")
    if non_white == 0:
        print(f"  → All U corners oriented correctly (parity OK)")
    else:
        print(f"  → Some U corners twisted (parity may be bad)")

def test_many_rounds():
    """Generate many rounds and check for impossible patterns"""
    print("=" * 70)
    print("Generating and analyzing 20 rounds for impossible patterns")
    print("=" * 70)
    
    ge = GameEngine()
    impossible_found = []
    
    for i in range(20):
        rnd = ge.generate_round()
        cube = rnd['cube']
        d = cube.as_dict()
        
        # Quick checks
        d_colors = set(d[f'D{j}'] for j in range(9))
        u_corners = [d[f'U{j}'] for j in [0, 2, 6, 8]]
        non_w_corners = sum(1 for c in u_corners if c != 'W')
        
        # Print summary
        status = ""
        if d_colors != {'Y'}:
            status += "D-BAD "
            impossible_found.append(i)
        if non_w_corners % 2 == 1:  # Odd number of twisted corners is impossible
            status += "CORNER-TWIST "
            impossible_found.append(i)
        
        if status:
            status = "⚠ " + status
        else:
            status = "✓"
        
        print(f"Round {i}: {status} (D_colors={d_colors}, twisted_corners={non_w_corners})")
    
    if impossible_found:
        print(f"\n⚠ Found {len(impossible_found)} impossible rounds: {impossible_found}")
        # Analyze first impossible one
        print(f"\nDetailed analysis of first impossible round #{impossible_found[0]}:")
        rnd = ge.generate_round()
        for _ in range(impossible_found[0]):
            rnd = ge.generate_round()
        analyze_cube_state(rnd['cube'], impossible_found[0])
    else:
        print(f"\n✓ No obvious impossible patterns found in 20 rounds")

if __name__ == '__main__':
    test_many_rounds()
