#!/usr/bin/env python3
"""
Trace actual game generation to see where states go wrong
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.game import GameEngine
from pll_trainer.pll_db import OLL_SAMPLE

print("OLL samples available:", list(OLL_SAMPLE.keys())[:10], f"... ({len(OLL_SAMPLE)} total)\n")

ge = GameEngine()

print(f"Uniform PLL variants: {len(ge.uniform_pll_keys)}")
print("First few:", ge.uniform_pll_keys[:5], "\n")

# Generate 5 rounds and trace each
for round_num in range(5):
    print(f"=== Round {round_num} ===")
    
    rnd = ge.generate_round()
    
    pll_name = rnd.get('chosen_pll', '?')
    oll_name = rnd.get('chosen_oll', '?')
    auf = rnd.get('auf', '?')
    
    print(f"PLL: {pll_name}, AUF: '{auf}', OLL: {oll_name}")
    
    # Check visible and true_map
    visible = rnd['visible']
    true_map = rnd['true_map']
    
    visible_u = [visible.get(f'U{i}', '?') for i in range(9)]
    true_u = [true_map.get(f'U{i}', '?') for i in range(9)]
    
    print(f"  Visible U: {set(visible_u)}")
    print(f"  True U: {set(true_u)}")
    
    # Check D layer
    visible_d = [visible.get(f'D{i}', '?') for i in range(9)]
    true_d = [true_map.get(f'D{i}', '?') for i in range(9)]
    
    print(f"  Visible D: {set(visible_d)}")
    print(f"  True D: {set(true_d)}")
    
    # Check if impossible
    true_d_all = set(true_d)
    if true_d_all != {'Y'}:
        print(f"  ⚠ D layer NOT uniform: {true_d}")
    
    print()
