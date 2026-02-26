#!/usr/bin/env python3
"""
Trace generation pipeline to find where U layer gets corrupted
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, invert_alg, build_pll_variants

def trace_generation():
    """Manually trace one round generation step by step"""
    
    print("=" * 70)
    print("Tracing generation pipeline")
    print("=" * 70)
    
    # Step 1: Start with solved
    print("\nStep 1: Start with solved cube")
    c_solved = Cube()
    print(f"U layer: {[c_solved.as_dict()[f'U{i}'] for i in range(9)]}")
    
    # Step 2: Apply an AUF + inv(PLL)
    print("\nStep 2: Apply AUF + inv(PLL) = U + inv(H-Perm)")
    auf = "U"
    pll_name = "H-Perm"
    pll_alg = PLL_SAMPLE.get(pll_name, '')
    inv_pll = invert_alg(pll_alg)
    
    c_base = Cube()
    c_base.apply_sequence(auf)
    print(f"  After AUF='{auf}': U layer = {[c_base.as_dict()[f'U{i}'] for i in range(9)]}")
    
    c_base.apply_sequence(inv_pll)
    print(f"  After inv('{pll_name}'): U layer = {[c_base.as_dict()[f'U{i}'] for i in range(9)]}")
    print(f"    Full pll_alg: '{pll_alg}'")
    print(f"    inv_pll: '{inv_pll}'")
    
    # Check if U face is uniform
    u_colors = set(c_base.as_dict()[f'U{i}'] for i in range(9))
    print(f"  U face uniform? {len(u_colors) == 1}, colors: {u_colors}")
    
    # Step 3: Apply random OLL inverse
    print("\nStep 3: Apply inv(OLL)")
    oll_name = "#32"  # Pick a specific one
    oll_alg = OLL_SAMPLE.get(oll_name, '')
    inv_oll = invert_alg(oll_alg)
    
    print(f"  OLL name: {oll_name}")
    print(f"  OLL alg: '{oll_alg}'")
    print(f"  inv_oll: '{inv_oll}'")
    
    c_pre = c_base.copy()
    c_pre.apply_sequence(inv_oll)
    
    pre_u = [c_pre.as_dict()[f'U{i}'] for i in range(9)]
    print(f"  After inv(OLL): U layer = {pre_u}")
    
    # Step 4: Apply OLL (to see what we should get)
    c_post = c_base.copy()
    c_post.apply_sequence(oll_alg)
    
    post_u = [c_post.as_dict()[f'U{i}'] for i in range(9)]
    print(f"  After OLL: U layer = {post_u}")
    print(f"  Is U layer uniform? {len(set(post_u)) == 1}")
    
    # Extra check: What colors appear in different faces?
    print(f"\nFinal state colors by face:")
    for face in ['U', 'D', 'F', 'B', 'R', 'L']:
        colors = [c_post.as_dict()[f'{face}{i}'] for i in range(9)]
        unique = set(colors)
        print(f"  {face}: {unique}")

def check_pll_variants():
    """Check if variant building has issues"""
    print("\n" + "=" * 70)
    print("Checking PLL variant building")
    print("=" * 70)
    
    variants = build_pll_variants()
    
    # Check first few variants
    for key in list(variants.keys())[:3]:
        v = variants[key]
        u_colors = set(v[f'U{i}'] for i in range(9))
        print(f"{key}: U colors = {u_colors}")

if __name__ == '__main__':
    trace_generation()
    check_pll_variants()
