#!/usr/bin/env python3
"""
Diagnostic test to identify the root cause of "impossible states":
1. Check if pre_oll (visible) and post_oll (true_map) are correctly distinct
2. Check if the generation pipeline actually follows AUF -> inv(PLL) -> inv(OLL)
3Check if any states violate fundamental cube constraints
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
from pll_trainer.game import VISIBLE_POS, INPUT_POS
from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, invert_alg
import json

def test_generation_correctness():
    """Manually test the generation pipeline step by step"""
    print("=" * 70)
    print("Testing generation pipeline correctness")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    
    ge = GameEngine()
    
    # Test 5 rounds with detailed output
    for round_num in range(5):
        print(f"\n--- Round {round_num + 1} ---")
        
        # Step 1: Manually recreate generation
        if not ge.uniform_pll_keys:
            print("ERROR: No uniform PLL variants found!")
            continue
        
        key = ge.uniform_pll_keys[0]  # Use first uniform variant for reproducibility
        name, auf_idx = key.split('@')
        auf_idx = int(auf_idx)
        auf = ge.aufs[auf_idx]
        
        print(f"Selected PLL: {name}, AUF: '{auf}'")
        
        # Manually apply AUF + inv(PLL)
        base = Cube()
        if auf:
            base.apply_sequence(auf)
        
        pll_alg = PLL_SAMPLE.get(name, '')
        inv_pll = invert_alg(pll_alg)
        
        if inv_pll:
            base.apply_sequence(inv_pll)
        
        print(f"After AUF + inv(PLL):")
        print(f"  U face uniformity: {len(set(base.as_dict()[f'U{i}'] for i in range(9))) == 1}")
        print(f"  Is valid: {base.is_valid()}")
        
        # Check what the variants dict says
        expected_state = ge.variants[key]
        matches = all(base.as_dict()[p] == expected_state[p] for p in VISIBLE_POS)
        print(f"  Matches precomputed variant: {matches}")
        
        # Step 2: Apply inverse OLL to get pre-OLL state
        oll_name = list(OLL_SAMPLE.keys())[0]
        oll_alg = OLL_SAMPLE.get(oll_name, '')
        inv_oll = invert_alg(oll_alg)
        
        pre_oll = base.copy()
        if inv_oll:
            pre_oll.apply_sequence(inv_oll)
        
        print(f"After inv(OLL '{oll_name}'):")
        print(f"  Is valid: {pre_oll.is_valid()}")
        
        # Step 3: Apply OLL to get post-OLL
        post_oll = base.copy()  # start from base again
        if oll_alg:
            post_oll.apply_sequence(oll_alg)
        
        print(f"After OLL '{oll_name}':")
        print(f"  U face uniformity: {len(set(post_oll.as_dict()[f'U{i}'] for i in range(9))) == 1}")
        print(f"  Is valid: {post_oll.is_valid()}")
        
        # Step 4: Compare visible (pre-OLL) and true_map (post-OLL)
        visible_sample = {p: pre_oll.as_dict()[p] for p in ['U0', 'U4', 'F0', 'F1', 'R0']}
        true_sample = {p: post_oll.as_dict()[p] for p in ['U0', 'U4', 'F0', 'F1', 'R0']}
        
        print(f"Sample visible (pre-OLL): {visible_sample}")
        print(f"Sample true_map (post-OLL): {true_sample}")
        print(f"Are they different? {visible_sample != true_sample}")
        
        # Step 5: Check if pre-OLL U face is actually mixed
        pre_u_colors = [pre_oll.as_dict()[f'U{i}'] for i in range(9)]
        unique_u_pre = set(pre_u_colors)
        print(f"Pre-OLL U face colors: {unique_u_pre} (mixed={len(unique_u_pre) > 1})")

def check_uniform_pll_variants():
    """Verify that precomputed uniform_pll_keys actually have uniform U faces"""
    print("\n" + "=" * 70)
    print("Checking uniform PLL variants correctness")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    
    ge = GameEngine()
    
    errors = []
    for i, key in enumerate(ge.uniform_pll_keys[:5]):  # Check first 5
        variant = ge.variants[key]
        u_colors = set(variant[f'U{j}'] for j in range(9))
        
        if len(u_colors) != 1:
            errors.append(f"Key {key}: U face NOT uniform! Colors: {u_colors}")
        else:
            print(f"✓ {key}: U face uniform ({list(u_colors)[0]})")
    
    if errors:
        print("\n⚠ ERRORS:")
        for e in errors:
            print(f"  {e}")
        return False
    
    return True

def test_visible_vs_true_map():
    """Run actual game generation and compare visible vs true_map"""
    print("\n" + "=" * 70)
    print("Testing actual game generation")
    print("=" * 70)
    
    from pll_trainer.game import GameEngine
    
    ge = GameEngine()
    
    for i in range(3):
        rnd = ge.generate_round()
        
        visible = rnd['visible']
        true_map = rnd['true_map']
        
        # Extract samples
        v_sample = {p: visible.get(p) for p in ['U0', 'U4', 'F0', 'R0']}
        t_sample = {p: true_map.get(p) for p in ['U0', 'U4', 'F0', 'R0']}
        
        # Check if they're truly different
        visible_u_colors = set(visible.get(f'U{j}') for j in range(9))
        true_u_colors = set(true_map.get(f'U{j}') for j in range(9))
        
        print(f"\nRound {i+1}:")
        print(f"  visible U colors: {visible_u_colors} (mixed={len(visible_u_colors) > 1})")
        print(f"  true_map U colors: {true_u_colors} (uniform={len(true_u_colors) == 1})")
        print(f"  visible != true_map? {v_sample != t_sample}")
        print(f"  PLL: {rnd.get('chosen_pll')}, OLL: {rnd.get('chosen_oll')}")

if __name__ == '__main__':
    test_generation_correctness()
    check_uniform_pll_variants()
    test_visible_vs_true_map()
    
    print("\n" + "=" * 70)
    print("DIAGNOSIS SUMMARY")
    print("=" * 70)
    print("✓ If all tests pass, generation logic is correct")
    print("✓ If visible has mixed U and true_map has uniform U, state distinction is correct")
    print("⚠ If show_answer now shows all 4 sides, that issue is fixed")
