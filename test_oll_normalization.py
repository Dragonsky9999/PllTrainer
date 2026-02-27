#!/usr/bin/env python3
"""Test OLL normalization and verify all OLLs are usable."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from pll_trainer.game import GameEngine
from pll_trainer.pll_db import ALL_OLL_SAMPLE
from collections import Counter

print("=" * 60)
print("OLL NORMALIZATION TEST")
print("=" * 60)

# Check normalization
print("\nOLL Normalization Status:")
prefixes = {'y': 0, "y'": 0, 'y2': 0, 'x': 0, "x'": 0, 'x2': 0, 'z': 0, "z'": 0, 'z2': 0, 'none': 0}
for name, alg in ALL_OLL_SAMPLE.items():
    if not alg:
        continue
    first_token = alg.split()[0]
    if first_token in prefixes:
        prefixes[first_token] += 1
    else:
        prefixes['none'] += 1

for prefix, count in sorted(prefixes.items()):
    if count > 0:
        print(f"  {prefix:8s}: {count:2d} OLLs")

# ensure normalization removed all rotation prefixes; any nonzero count
# (except 'none') indicates a problem
rot_total = sum(count for p, count in prefixes.items() if p != 'none')
assert rot_total == 0, f"Normalization left {rot_total} rotated algorithms"

print(f"\nTotal OLLs: {len(ALL_OLL_SAMPLE)}")

# Instead of random sampling, deterministically check each OLL once.
print("\n" + "=" * 60)
print("REACHABILITY TEST")
print("=" * 60)

engine = GameEngine()
reachable = []
unreachable = []
for oll_name in sorted(ALL_OLL_SAMPLE.keys()):
    if engine.find_round_for_oll(oll_name) is not None:
        reachable.append(oll_name)
    else:
        unreachable.append(oll_name)

print(f"\nReachable OLLs: {len(reachable)}/{len(ALL_OLL_SAMPLE)}")
if reachable:
    print("  ", ", ".join(reachable))
if unreachable:
    print(f"Unreachable OLLs ({len(unreachable)}):")
    print("  ", ", ".join(unreachable))
else:
    print("\n✓ All OLLs can be generated at least once")
