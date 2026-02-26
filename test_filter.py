#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.pll_db import PLL_SAMPLE, OLL_SAMPLE, _has_advanced_moves

print("PLL Count (after filtering):", len(PLL_SAMPLE))
print("OLL Count (after filtering):", len(OLL_SAMPLE))

# Count how many have advanced moves
from pll_trainer.alg_fetcher import load_local
import json

_data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'data'))
_pll_path = os.path.join(_data_dir, 'pll.json')
_oll_path = os.path.join(_data_dir, 'oll.json')

raw_pll = load_local(_pll_path) or {}
raw_oll = load_local(_oll_path) or {}

print(f"\nRaw PLL loaded: {len(raw_pll)}")
print(f"Raw OLL loaded: {len(raw_oll)}")

pll_with_advanced = sum(1 for alg in raw_pll.values() if _has_advanced_moves(alg))
oll_with_advanced = sum(1 for alg in raw_oll.values() if _has_advanced_moves(alg))

print(f"\nPLL with advanced moves: {pll_with_advanced}")
print(f"OLL with advanced moves: {oll_with_advanced}")

print(f"\nPLL kept: {len(PLL_SAMPLE)}/{len(raw_pll)}")
print(f"OLL kept: {len(OLL_SAMPLE)}/{len(raw_oll)}")

# Test if these work
print("\n" + "="*50)
print("Testing filtered OLL/PLL:")

from pll_trainer.cube import Cube
from pll_trainer.pll_db import invert_alg

errors = 0
for name, alg in list(OLL_SAMPLE.items())[:5]:
    c = Cube()
    try:
        c.apply_sequence(alg)
        if not c.is_valid():
            print(f"⚠ {name}: INVALID state after apply")
            errors += 1
    except Exception as e:
        print(f"✗ {name}: {e}")
        errors += 1

if errors == 0:
    print("✓ All tested OLL work correctly")
