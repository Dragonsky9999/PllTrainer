#!/usr/bin/env python3
"""
Check what OLL actually gets selected
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.pll_db import OLL_SAMPLE, PLL_SAMPLE

print("PLL_SAMPLE loaded:")
for name, alg in list(PLL_SAMPLE.items())[:5]:
    print(f"  {name}: '{alg}'")

print(f"\nTotal PLL_SAMPLE: {len(PLL_SAMPLE)}\n")

print("OLL_SAMPLE loaded:")
for i, (name, alg) in enumerate(OLL_SAMPLE.items()):
    status = "✓" if alg else "✗ EMPTY"
    if i < 10:
        print(f"  {name}: '{alg[:30]}...' {status}")
    if not alg:
        print(f"  ⚠ {name} is EMPTY")

print(f"\nTotal OLL_SAMPLE: {len(OLL_SAMPLE)}")

# Count empty OLLs
empty_count = sum(1 for alg in OLL_SAMPLE.values() if not alg)
print(f"Empty OLL algorithms: {empty_count}")
