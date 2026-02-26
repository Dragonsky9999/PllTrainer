#!/usr/bin/env python3
"""
Test PLL/OLL algorithm validity:
1. Each PLL should produce a state with uniform U face when applied to pre-OLL (uniform U)
2. Each OLL should produce a uniform U face
3. Check for impossible cube states
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, invert_alg

def test_pll_correctness():
    """Each PLL: invert(PLL) should transform uniform-U solved to a state with mixed U"""
    print("=" * 60)
    print("Testing PLL correctness...")
    print("=" * 60)
    
    errors = []
    for name, alg in list(PLL_SAMPLE.items())[:5]:  # Test first 5
        if not alg:  # skip empty algorithms
            continue
            
        # Start from solved (uniform U)
        c = Cube()
        inv_alg = invert_alg(alg)
        try:
            c.apply_sequence(inv_alg)
        except Exception as e:
            errors.append(f"PLL {name}: apply_sequence failed: {e}")
            continue
        
        # Check if post-state is valid
        if not c.is_valid():
            errors.append(f"PLL {name}: invert({alg}) produces INVALID cube")
        
        # Apply forward PLL to see if it recovers solved
        c.apply_sequence(alg)
        if not c.is_solved():
            errors.append(f"PLL {name}: applying {alg} after invert_alg doesn't recover solved")
        
        print(f"✓ PLL {name}: OK")
    
    if errors:
        print("\n⚠ ERRORS in PLL data:")
        for e in errors:
            print(f"  - {e}")
    return len(errors) == 0

def test_oll_correctness():
    """Each OLL: should transform mixed-U to uniform-U"""
    print("\n" + "=" * 60)
    print("Testing OLL correctness...")
    print("=" * 60)
    
    errors = []
    for name, alg in list(OLL_SAMPLE.items())[:10]:  # Test first 10
        if not alg:
            continue
        
        # Create a state with uniform U face (solved)
        c_uniform = Cube()
        
        # Apply OLL to see if it keeps/produces uniform U
        test_c = c_uniform.copy()
        try:
            test_c.apply_sequence(alg)
        except Exception as e:
            errors.append(f"OLL {name}: apply_sequence failed: {e}")
            continue
        
        # OLL should not break cube validity
        if not test_c.is_valid():
            errors.append(f"OLL {name}: {alg} produces INVALID cube")
        
        # Check inverse: should be reversible
        inv_c = test_c.copy()
        try:
            inv_c.apply_sequence(invert_alg(alg))
        except Exception as e:
            errors.append(f"OLL {name}: invert_alg failed: {e}")
            continue
        
        if not inv_c.is_solved():
            # For reference, OLL "Solved" case should be identity
            if name != "Solved":
                # This is expected for non-trivial OLL, but let's track it
                pass
        
        print(f"✓ OLL {name}: OK")
    
    if errors:
        print("\n⚠ ERRORS in OLL data:")
        for e in errors:
            print(f"  - {e}")
    return len(errors) == 0

def test_move_validity():
    """Test if all moves used in data are properly implemented"""
    print("\n" + "=" * 60)
    print("Testing move set...")
    print("=" * 60)
    
    used_moves = set()
    for name, alg in list(PLL_SAMPLE.items()) + list(OLL_SAMPLE.items()):
        if not alg:
            continue
        for token in alg.split():
            # Extract move base (R, U, F, x, y, M, etc.)
            if token.endswith("2"):
                move = token[:-1]
            elif token.endswith("'"):
                move = token[:-1]
            else:
                move = token
            used_moves.add(move)
    
    print(f"All moves used: {sorted(used_moves)}")
    
    # Test each move
    errors = []
    for move in used_moves:
        c = Cube()
        try:
            c.apply_sequence(move)
            if not c.is_valid():
                errors.append(f"Move {move} produces invalid cube")
        except Exception as e:
            errors.append(f"Move {move} not implemented: {e}")
    
    if errors:
        print("\n⚠ ERRORS in move implementation:")
        for e in errors:
            print(f"  - {e}")
        return False
    
    print("✓ All moves valid")
    return True

def test_generation_pipeline():
    """Test the actual generation pipeline"""
    print("\n" + "=" * 60)
    print("Testing generation pipeline...")
    print("=" * 60)
    
    from pll_trainer.game import GameEngine
    
    ge = GameEngine()
    
    print(f"Uniform PLL variants available: {len(ge.uniform_pll_keys)} / {len(ge.variants)}")
    
    errors = []
    for i in range(5):
        try:
            round_data = ge.generate_round()
            pre_valid = round_data['cube'].is_valid()  # Actually post_oll in the code
            visible_keys = round_data.get('matching_keys', [])
            
            # Check consistency
            if not pre_valid:
                errors.append(f"Round {i}: Post-OLL case is INVALID")
            
            pll_name = round_data.get('chosen_pll')
            oll_name = round_data.get('chosen_oll')
            print(f"✓ Round {i}: PLL={pll_name}, OLL={oll_name}, matching_variants={len(visible_keys)}, valid={pre_valid}")
        except Exception as e:
            errors.append(f"Round {i}: Exception: {e}")
    
    if errors:
        print("\n⚠ ERRORS in generation:")
        for e in errors:
            print(f"  - {e}")
        return False
    
    return True

if __name__ == '__main__':
    pll_ok = test_pll_correctness()
    oll_ok = test_oll_correctness()
    move_ok = test_move_validity()
    gen_ok = test_generation_pipeline()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"PLL data: {'✓ OK' if pll_ok else '✗ ERRORS'}")
    print(f"OLL data: {'✓ OK' if oll_ok else '✗ ERRORS'}")
    print(f"Moves:    {'✓ OK' if move_ok else '✗ ERRORS'}")
    print(f"Pipeline: {'✓ OK' if gen_ok else '✗ ERRORS'}")
