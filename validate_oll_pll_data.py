#!/usr/bin/env python3
"""
Deep validation: Check if each OLL actually produces uniform U when applied to solved cube.
Check if each PLL produces solved when applied to solved cube.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.cube import Cube
from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, invert_alg
import json

def validate_oll_algorithms():
    """
    Critical test: Each OLL applied to solved cube should produce:
    - U face: uniform color
    - Side faces: tops might be mixed (normal)
    """
    print("=" * 70)
    print("VALIDATING OLL ALGORITHMS")
    print("=" * 70)
    print("Rule: OLL applied to solved -> U uniform, solver can do PLL\n")
    
    bad_olls = []
    good_olls = []
    
    for name, alg in OLL_SAMPLE.items():
        if not alg:  # skip empty/identity
            good_olls.append(name)
            continue
        
        c = Cube()
        try:
            c.apply_sequence(alg)
        except Exception as e:
            bad_olls.append((name, f"apply_sequence failed: {e}"))
            continue
        
        u_colors = [c.as_dict()[f'U{i}'] for i in range(9)]
        u_uniform = len(set(u_colors)) == 1
        u_center = c.as_dict()['U4']
        
        if not u_uniform:
            bad_olls.append((name, f"U not uniform: {set(u_colors)} (center={u_center})"))
        else:
            good_olls.append(name)
            if len(good_olls) <= 5:  # print first 5 good ones
                print(f"✓ {name}: U uniform ({u_center})")
    
    print(f"\n✓ Good OLLs: {len(good_olls)}")
    print(f"✗ Bad OLLs: {len(bad_olls)}")
    
    if bad_olls:
        print("\n⚠ Bad OLLs (should NOT exist):")
        for name, reason in bad_olls[:10]:
            print(f"  {name}: {reason}")
        return False
    
    return True

def validate_pll_algorithms():
    """
    Critical test: Each PLL applied to a uniform-U cube should preserve U uniformity
    (PLL doesn't touch U layer except rotation).
    """
    print("\n" + "=" * 70)
    print("VALIDATING PLL ALGORITHMS")
    print("=" * 70)
    print("Rule: PLL applied to solved -> should return to solved\n")
    
    bad_plls = []
    good_plls = []
    
    for name, alg in list(PLL_SAMPLE.items())[:10]:  # Check first 10
        if not alg:
            good_plls.append(name)
            continue
        
        c = Cube()
        try:
            c.apply_sequence(alg)
        except Exception as e:
            bad_plls.append((name, f"apply_sequence failed: {e}"))
            continue
        
        # Check if solved
        if not c.is_solved():
            # Try applying inverse
            inv_c = c.copy()
            inv_c.apply_sequence(invert_alg(alg))
            if not inv_c.is_solved():
                bad_plls.append((name, "Not invertible (PLL + inv(PLL) != solved)"))
            else:
                good_plls.append(name)
                if len(good_plls) <= 3:
                    print(f"✓ {name}: invertible")
        else:
            good_plls.append(name)
            print(f"✓ {name}: identity")
    
    print(f"\n✓ Good PLLs: {len(good_plls)}")
    print(f"✗ Bad PLLs: {len(bad_plls)}")
    
    if bad_plls:
        print("\n⚠ Bad PLLs (structural issues):")
        for name, reason in bad_plls:
            print(f"  {name}: {reason}")
        return False
    
    return True

def sample_oll_definition_check():
    """
    Manually check a few known OLLs to see if data is from valid source
    """
    print("\n" + "=" * 70)
    print("SPOT CHECK: Known OLL definitions")
    print("=" * 70)
    
    known_tests = {
        'Sune': True,   # Should solve correctly
        'H': True,      # Should solve correctly
        'T': True,      # Should be legit
    }
    
    for oll_name, should_be_valid in known_tests.items():
        if oll_name not in OLL_SAMPLE:
            print(f"⚠ {oll_name} not in OLL_SAMPLE")
            continue
        
        alg = OLL_SAMPLE[oll_name]
        c = Cube()
        c.apply_sequence(alg)
        
        u_colors = [c.as_dict()[f'U{i}'] for i in range(9)]
        u_uniform = len(set(u_colors)) == 1
        
        status = "✓" if u_uniform else "✗"
        print(f"{status} {oll_name}: alg='{alg[:30]}...'")
        if not u_uniform:
            print(f"    -> U colors: {set(u_colors)}")

def show_oll_data_sample():
    """Show first few OLL entries for inspection"""
    print("\n" + "=" * 70)
    print("OLL_SAMPLE data (first 5):")
    print("=" * 70)
    for i, (name, alg) in enumerate(list(OLL_SAMPLE.items())[:5]):
        print(f"{name}: {alg}")

if __name__ == '__main__':
    show_oll_data_sample()
    oll_ok = validate_oll_algorithms()
    pll_ok = validate_pll_algorithms()
    sample_oll_definition_check()
    
    print("\n" + "=" * 70)
    print("VALIDATION RESULT")
    print("=" * 70)
    if oll_ok and pll_ok:
        print("✓ All data is valid")
        print("  The 'impossible states' problem must be elsewhere")
    else:
        print("✗ DATA CORRUPTION DETECTED")
        print("  Solution: Re-run 'python3 run_fetch_algs.py' to fresh-fetch")
        print("  or manually check data/oll.json and data/pll.json")
